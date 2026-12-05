"""Test clips made with the pinned FFmpeg in build\\ffmpeg (pwsh scripts\\get-ffmpeg.ps1)."""

import subprocess
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "build" / "ffmpeg"
FFMPEG = TOOLS / "ffmpeg.exe"
FFPROBE = TOOLS / "ffprobe.exe"
if not FFMPEG.is_file():
    raise RuntimeError(f"No {FFMPEG}: run pwsh scripts\\get-ffmpeg.ps1 first")

SMALL = "testsrc2=size=640x360:rate=30"
NOISY = "testsrc2=size=1280x720:rate=30,noise=alls=60:allf=t"  # barely compressible: a big input


def ffmpeg(*args):
    subprocess.run([FFMPEG, "-v", "error", "-y", *args], check=True)


def make_clip(path: Path, seconds: int = 2, video: str = SMALL, bitrate: str = "1M") -> Path:
    ffmpeg("-f", "lavfi", "-i", video, "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000",
           "-t", str(seconds), "-c:v", "libx264", "-preset", "ultrafast", "-b:v", bitrate,
           "-c:a", "aac", "-shortest", str(path))  # fmt: skip
    return path


def probe(path: Path, entries: str) -> list[str]:
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", entries, "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout  # fmt: skip
    return out.split()


def duration(path: Path) -> float:
    return float(probe(path, "format=duration")[0])
