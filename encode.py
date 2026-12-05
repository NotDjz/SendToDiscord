"""Re-encoding a video to fit a size limit: the decisions as pure functions, then the FFmpeg runs. No UI here."""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

# 1 MB = 1048576 bytes = ~8388 kbit; 5 % of the target is left for the container overhead.
KBIT_PER_MB = 8388
OVERHEAD_PERCENT = 5
DEFAULT_AUDIO_KBPS = 96
LOW_AUDIO_KBPS = 64
MIN_VIDEO_KBPS = 150

# (minimum video kbps, max height, fps), best first: 2K at 60 fps on 200 kbps is a mush of pixels.
TIERS = ((4000, 1080, 60), (2000, 1080, 30), (1000, 720, 30), (500, 480, 30))
LOWEST = (360, 24)

_DURATION = re.compile(r"(\d+)(?:\.(\d*))?")
_COMPONENT = re.compile(r"^\[[^\]]*\] ")


@dataclass(frozen=True)
class Plan:
    video_kbps: int
    audio_kbps: int
    max_height: int
    fps: int
    too_long: bool  # the video floor was hit: the result is poor and may exceed the limit


def parse_duration(text: str) -> int | None:
    """ffprobe's duration ("26.040000") in whole centiseconds, truncated; None if it is not a plain number."""
    m = _DURATION.fullmatch(text.strip())
    if not m:
        return None
    return int(m[1]) * 100 + int((m[2] or "").ljust(2, "0")[:2])


def tier(video_kbps: int) -> tuple[int, int]:
    """(max height, fps) for the video bitrate available."""
    for floor, height, fps in TIERS:
        if video_kbps >= floor:
            return height, fps
    return LOWEST


def plan(duration_cs: int, target_mb: int, audio_kbps: int = DEFAULT_AUDIO_KBPS) -> Plan:
    total = target_mb * KBIT_PER_MB * (100 - OVERHEAD_PERCENT) // max(duration_cs, 1)
    video = total - audio_kbps
    height, fps = tier(video)
    if (height, fps) != LOWEST:
        return Plan(video, audio_kbps, height, fps, False)
    # The lowest tier also lowers the audio; the video keeps the bitrate computed with the full audio.
    return Plan(max(video, MIN_VIDEO_KBPS), LOW_AUDIO_KBPS, height, fps, video < MIN_VIDEO_KBPS)


def output_path(src: Path) -> Path:
    return src.with_name(f"{src.stem}_discord.mp4")


def parse_progress(line: str) -> int | None:
    """Microseconds encoded so far, from one line of FFmpeg's -progress output; None for any other line."""
    key, _, value = line.strip().partition("=")
    return int(value) if key == "out_time_us" and value.isdigit() else None


def failure_reason(log: str, code: int) -> str:
    """The cause FFmpeg gave, from its error log: the first line, where it names the problem (the lines after it
    only report the consequences), without its "[component @ address]" prefix."""
    for line in log.splitlines():
        if line := _COMPONENT.sub("", line).strip():
            return line
    return f"FFmpeg stopped with code {code}"


def find_tool(name: str, app_dir: Path, path_env: str) -> Path | None:
    """name.exe beside the app first, then in the absolute folders of PATH. Never the current folder: an
    ffmpeg.exe planted beside a video would otherwise run (cmd and Windows' own search look there first)."""
    folders = [app_dir] + [Path(p) for p in path_env.split(os.pathsep) if p]
    for folder in folders:
        candidate = folder / f"{name}.exe"
        if folder.is_absolute() and candidate.is_file():
            return candidate
    return None


# ─── Running FFmpeg ───────────────────────────────────────────────────────────────────────────────────────────────

CREATE_NO_WINDOW = 0x08000000  # the app has no console: FFmpeg must not open one


@dataclass(frozen=True)
class Tools:
    ffmpeg: Path
    ffprobe: Path


@dataclass(frozen=True)
class Result:
    status: str  # "ok", "skipped", "failed" or "cancelled"
    message: str = ""
    output: Path | None = None
    size: int = 0
    too_long: bool = False


def app_dir() -> Path:
    """Where the bundled FFmpeg is: beside the installed exe, or build\ffmpeg when run from the sources."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent / "build" / "ffmpeg"


def locate_tools() -> Tools | None:
    path = os.environ.get("PATH", "")
    ffmpeg, ffprobe = (find_tool(name, app_dir(), path) for name in ("ffmpeg", "ffprobe"))
    return Tools(ffmpeg, ffprobe) if ffmpeg and ffprobe else None


def probe_duration(src: Path, tools: Tools) -> int | None:
    try:
        return _probe(src, tools)
    except subprocess.TimeoutExpired:  # a stalled share or a malformed stream: skip it, do not hang
        return None


def _probe(src: Path, tools: Tools) -> int | None:
    # file: makes FFmpeg read a file whatever the name looks like (no protocol such as concat: or http:).
    run = subprocess.run(
        [tools.ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", f"file:{src}"],
        capture_output=True, encoding="utf-8", errors="replace", creationflags=CREATE_NO_WINDOW, timeout=60,
    )  # fmt: skip
    return parse_duration(run.stdout) if run.returncode == 0 else None


def encode(
    src: Path,
    target_mb: int,
    tools: Tools,
    on_progress: Callable[[int, float], None] = lambda stage, fraction: None,
    cancel: threading.Event | None = None,
) -> Result:
    """Two-pass x264 into <name>_discord.mp4 beside src. on_progress(stage 1 or 2, fraction of that pass) is called
    from this thread. The output is written as .part and renamed only once both passes succeed, so a failure or a
    cancel leaves neither a truncated file nor a replaced older one."""
    src = Path(src)
    cancel = cancel or threading.Event()
    duration_cs = probe_duration(src, tools)
    if duration_cs is None:
        return Result("skipped", "Not a video, or FFmpeg cannot read it")
    duration_cs = max(duration_cs, 1)  # under 10 ms truncates to 0: progress divides by it
    p = plan(duration_cs, target_mb)
    out = output_path(src)
    part = out.with_name(out.name + ".part")
    work = Path(tempfile.mkdtemp(prefix="sendtodiscord-"))  # the pass log: a folder of its own per encode
    passlog = str(work / "pass")
    common = ["-c:v", "libx264", "-preset", "slow", "-b:v", f"{p.video_kbps}k", "-pix_fmt", "yuv420p",
              "-fpsmax", str(p.fps), "-vf", f"scale=-2:'min({p.max_height},ih)':flags=lanczos"]  # fmt: skip
    passes = (
        [*common, "-pass", "1", "-passlogfile", passlog, "-an", "-f", "null", "NUL"],
        [*common, "-pass", "2", "-passlogfile", passlog, "-c:a", "aac", "-b:a", f"{p.audio_kbps}k",
         "-movflags", "+faststart", "-f", "mp4", f"file:{part}"],
    )  # fmt: skip
    try:
        for stage, args in enumerate(passes, 1):
            status, message = _run_pass(tools.ffmpeg, src, args, stage, duration_cs, work, on_progress, cancel)
            if status != "ok":
                return Result(status, message)
        os.replace(part, out)
        return Result("ok", output=out, size=out.stat().st_size, too_long=p.too_long)
    finally:
        part.unlink(missing_ok=True)
        shutil.rmtree(work, ignore_errors=True)


def _run_pass(ffmpeg, src, args, stage, duration_cs, work, on_progress, cancel) -> tuple[str, str]:
    log = work / f"pass{stage}.log"
    with open(log, "wb") as errors:
        proc = subprocess.Popen(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-nostats", "-y", "-progress", "pipe:1",
             "-i", f"file:{src}", *args],
            stdout=subprocess.PIPE, stderr=errors, creationflags=CREATE_NO_WINDOW,
        )  # fmt: skip
        done = 0.0
        try:
            for raw in proc.stdout:
                us = parse_progress(raw.decode("ascii", "replace"))
                # FFmpeg's clock can step back near the end of a pass (muxer flush): progress never does.
                if us is not None and (fraction := min(us / (duration_cs * 10_000), 1.0)) > done:
                    done = fraction
                    on_progress(stage, done)
                if cancel.is_set():
                    return "cancelled", "Cancelled"
            proc.wait()
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            proc.stdout.close()
    if proc.returncode:
        return "failed", failure_reason(log.read_text(encoding="utf-8", errors="replace"), proc.returncode)
    return "ok", ""
