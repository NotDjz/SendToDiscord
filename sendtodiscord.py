"""SendToDiscord: drop videos on the window, or send them from Explorer, and get copies that fit Discord's limit.
Created by logblast."""

import json
import os
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

import sv_ttk

import encode
import win32

APP = "SendToDiscord"
WINDOW_TITLE = "SendToDiscord"
CONFIG = Path(os.environ.get("APPDATA", ".")) / APP / "config.json"
# (target MB, label): each target leaves headroom under Discord's limit.
LIMITS = ((19, "20 MB · Free"), (48, "50 MB · Nitro Basic"), (480, "500 MB · Nitro"))
DEFAULT_TARGET = 19
VIDEO_TYPES = "*.mp4 *.mkv *.mov *.avi *.webm *.m4v *.wmv *.flv *.ts *.mts *.m2ts *.3gp *.gif"
# Status colours per theme, on sv-ttk's own background: each passes 4.5:1.
COLORS = {
    "dark": {"dim": "#a0a0a0", "ok": "#6ccb5f", "warn": "#fce100", "error": "#ff99a4", "accent": "#63b3ed"},
    "light": {"dim": "#5c5c5c", "ok": "#0f7b0f", "warn": "#9d5d00", "error": "#c42b1c", "accent": "#0f6cbd"},
}


def load_target(path: Path) -> int:
    """The saved size limit; the free one if the file is missing, unreadable or holds anything else."""
    try:
        value = json.loads(path.read_text(encoding="utf-8")).get("target_mb")
    except (OSError, ValueError, AttributeError):
        return DEFAULT_TARGET
    return value if type(value) is int and value in dict(LIMITS) else DEFAULT_TARGET


def save_target(path: Path, target_mb: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"target_mb": target_mb}), encoding="utf-8")


def reveal_command(path: Path) -> list[str]:
    return ["explorer.exe", "/select,", str(path)]


def elide(name: str, width: int = 44) -> str:
    """Shorten from the middle, so the start and the extension stay readable."""
    return name if len(name) <= width else f"{name[: width - 13]}…{name[-12:]}"


def resource(name: str) -> Path:
    """A bundled file: in PyInstaller's folder, or in installer\\ when run from the sources."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent / "installer")) / name


class Row:
    """One file in the queue, on two lines: its name, then what is happening to it. The progress bar while it runs,
    then Show in folder once it is done, sit on the right."""

    def __init__(self, parent: ttk.Frame, path: Path):
        self.path = path
        self.output: Path | None = None
        frame = ttk.Frame(parent, padding=(0, 8))
        frame.columnconfigure(0, weight=1)
        self.name = ttk.Label(frame, text=elide(path.name, 64))
        self.status = ttk.Label(frame, text="Waiting", style="Dim.TLabel")
        self.bar = ttk.Progressbar(frame, length=160, maximum=100)
        self.reveal = ttk.Button(frame, text="Show in folder", command=self._reveal)
        self.name.grid(row=0, column=0, sticky="w")
        self.status.grid(row=1, column=0, sticky="w", pady=(2, 0))
        frame.pack(fill="x")
        ttk.Separator(parent).pack(fill="x")

    def running(self, stage: int, fraction: float) -> None:
        percent = round((stage - 1 + fraction) * 50)
        self.status.configure(text=f"Encoding · {percent}% · pass {stage} of 2", style="TLabel")
        self.bar.configure(value=percent)
        self.bar.grid(row=0, column=1, rowspan=2, padx=(16, 0))

    def finished(self, result: encode.Result) -> None:
        self.bar.grid_remove()
        if result.status == "ok":
            self.output = result.output
            text = f"OK · {result.size / 2**20:.1f} MB"
            if result.too_long:
                text += " · long for this limit, low quality"
            self.status.configure(text=text, style="Warn.TLabel" if result.too_long else "Ok.TLabel")
            self.reveal.grid(row=0, column=1, rowspan=2, padx=(16, 0))
        elif result.status == "skipped":
            self.status.configure(
                text=f"Skipped: {result.message[:1].lower()}{result.message[1:]}", style="Warn.TLabel"
            )
        elif result.status == "cancelled":
            self.status.configure(text="Cancelled", style="Dim.TLabel")
        else:
            self.status.configure(text=f"Failed: {elide(result.message, 80)}", style="Error.TLabel")

    def _reveal(self) -> None:
        subprocess.Popen(reveal_command(self.output))


class App:
    def __init__(self, root: tk.Tk, tools: encode.Tools | None, config: Path, files=()):
        self.root, self.tools, self.config = root, tools, config
        self.rows: list[Row] = []
        self.events: queue.Queue = queue.Queue()  # to the Tk thread, from the worker and from dropped files
        self.jobs: queue.Queue = queue.Queue()  # to the worker
        self.cancel = threading.Event()
        self.closed = False
        self.target = tk.IntVar(value=load_target(config))
        self._target_mb = self.target.get()  # read by the worker: Tk variables belong to the Tk thread
        self.target.trace_add("write", lambda *_: self._set_target())
        root.title(WINDOW_TITLE)
        root.geometry("680x520")
        root.minsize(560, 420)
        self._build()
        self.hwnd = win32.window_handle(root)
        win32.title_bar(self.hwnd, self.dark)
        self.receiver = win32.FileReceiver(self.hwnd, lambda paths: self.events.put(("add", paths)))
        self.worker = threading.Thread(target=self._work, daemon=True)
        self.worker.start()
        self._poll()
        self.add(files)

    # ─── Layout ───────────────────────────────────────────────────────────────────────────────────────────────

    def _build(self) -> None:
        theme = win32.system_theme()
        sv_ttk.set_theme(theme, root=self.root)
        self.dark = theme == "dark"
        colors = COLORS[theme]
        style = ttk.Style()
        for name, key in (("Dim", "dim"), ("Ok", "ok"), ("Warn", "warn"), ("Error", "error")):
            style.configure(f"{name}.TLabel", foreground=colors[key])
        style.configure("Hint.TLabel", font=("Segoe UI Variable Display", 15, "bold"))
        self.bg = style.lookup("TFrame", "background") or self.root.cget("background")
        self.colors = colors

        outer = ttk.Frame(self.root, padding=(20, 16, 20, 12))
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)  # the drop zone fills the window until the first file

        limits = ttk.Frame(outer)
        limits.grid(row=0, column=0, sticky="w")
        ttk.Label(limits, text="Size limit").pack(side="left", padx=(0, 12))
        for target_mb, label in LIMITS:
            ttk.Radiobutton(limits, text=label, value=target_mb, variable=self.target, style="Toggle.TButton").pack(
                side="left", padx=(0, 6)
            )

        self.outer = outer
        self.zone = tk.Canvas(outer, height=170, highlightthickness=0, bg=self.bg)
        self.zone.grid(row=1, column=0, sticky="nsew", pady=(14, 14))
        self.hint = ttk.Label(self.zone, text="Drop videos here", style="Hint.TLabel")
        self.sub = ttk.Label(
            self.zone, text="Each one is re-encoded beside the original as name_discord.mp4", style="Dim.TLabel"
        )
        self.browse = ttk.Button(self.zone, text="Browse…", style="Accent.TButton", command=self._browse)
        self.zone.bind("<Configure>", lambda e: self._draw_zone(e.width, e.height))

        queue_area = self.queue_area = ttk.Frame(outer)  # shown with the first file
        queue_area.columnconfigure(0, weight=1)
        queue_area.rowconfigure(0, weight=1)
        self.scroller = tk.Canvas(queue_area, highlightthickness=0, bg=self.bg)
        bar = ttk.Scrollbar(queue_area, orient="vertical", command=self.scroller.yview)
        self.scroller.configure(yscrollcommand=bar.set)
        self.scroller.grid(row=0, column=0, sticky="nsew")
        self.scrollbar = bar
        self.list = ttk.Frame(self.scroller)
        self.list.columnconfigure(1, weight=1)
        window = self.scroller.create_window(0, 0, window=self.list, anchor="nw")
        self.list.bind("<Configure>", lambda e: self._fit_list())
        self.scroller.bind(
            "<Configure>", lambda e: (self.scroller.itemconfigure(window, width=e.width), self._fit_list())
        )
        self.root.bind_all("<MouseWheel>", lambda e: self.scroller.yview_scroll(-e.delta // 120, "units"))

        footer = ttk.Frame(outer)
        footer.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        ttk.Separator(footer).pack(fill="x", pady=(0, 8))
        self.credits = ttk.Label(footer, text="SendToDiscord · created by logblast", style="Dim.TLabel")
        self.credits.pack(side="left")
        if self.tools is None:
            self.sub.configure(text="FFmpeg was not found beside the app or on PATH", style="Error.TLabel")
            self.browse.state(["disabled"])

    def _draw_zone(self, width: int, height: int) -> None:
        """A dashed frame around the drop zone, the app's glyph, and the text and button laid over it."""
        z, c = self.zone, self.colors
        z.delete("all")
        z.create_rectangle(1, 1, width - 2, height - 2, outline=c["dim"], dash=(4, 4))
        cx, top = width // 2, max((height - 140) // 2, 0)  # the 140 px block, centred
        cy = top + 16
        z.create_polygon(cx - 9, cy - 13, cx - 9, cy + 13, cx + 13, cy, fill=c["accent"])
        for side in (-1, 1):
            x0, x1 = cx + side * 30, cx + side * 22
            z.create_line(x0, cy - 9, x1, cy, x0, cy + 9, fill=c["accent"], width=3, capstyle="round")
        z.create_window(cx, top + 60, window=self.hint)
        z.create_window(cx, top + 86, window=self.sub)
        z.create_window(cx, top + 118, window=self.browse)

    def _fit_list(self) -> None:
        """Scroll region to the rows; the scrollbar only when they overflow."""
        self.scroller.configure(scrollregion=self.scroller.bbox("all"))
        if self.list.winfo_reqheight() > self.scroller.winfo_height():
            self.scrollbar.grid(row=0, column=1, sticky="ns")
        else:
            self.scrollbar.grid_remove()
            self.scroller.yview_moveto(0)

    # ─── Queue ────────────────────────────────────────────────────────────────────────────────────────────────

    def add(self, paths) -> None:
        if paths and not self.rows:  # the queue takes the room the drop zone had
            self.outer.rowconfigure(1, weight=0)
            self.outer.rowconfigure(2, weight=1)
            self.queue_area.grid(row=2, column=0, sticky="nsew")
        for p in paths:
            row = Row(self.list, Path(p))
            self.rows.append(row)
            if self.tools is None:
                row.finished(encode.Result("failed", "FFmpeg was not found beside the app or on PATH"))
            else:
                self.jobs.put((row, Path(p)))

    def _browse(self) -> None:
        paths = filedialog.askopenfilenames(
            parent=self.root, title="Choose videos", filetypes=[("Videos", VIDEO_TYPES), ("All files", "*.*")]
        )
        self.add(paths)

    def _set_target(self) -> None:
        self._target_mb = self.target.get()
        save_target(self.config, self._target_mb)

    def _work(self) -> None:
        """The worker thread: one encode at a time. Everything it reports goes through self.events."""
        while (job := self.jobs.get()) is not None:
            row, path = job

            def progress(stage, fraction, row=row):
                self.events.put(("progress", row, stage, fraction))

            try:
                result = encode.encode(path, self._target_mb, self.tools, progress, self.cancel)
            except OSError as e:  # e.g. the folder is read-only: this file fails, the queue goes on
                result = encode.Result("failed", e.strerror or str(e))
            self.events.put(("done", row, result))

    def _poll(self) -> None:
        if self.closed:
            return
        while not self.events.empty():
            kind, *args = self.events.get()
            if kind == "add":
                self.add(args[0])
            elif kind == "progress":
                args[0].running(*args[1:])
            else:
                args[0].finished(args[1])
        self._next_poll = self.root.after(100, self._poll)

    def close(self) -> None:
        """Stop the encode in progress (its .part is removed), drop what is still queued, then close."""
        if self.closed:
            return
        self.closed = True
        self.root.after_cancel(self._next_poll)
        self.cancel.set()
        while not self.jobs.empty():
            self.jobs.get()
        self.jobs.put(None)
        self.worker.join(timeout=15)
        self.receiver.close()
        self.root.destroy()


def hand_over(files: list[str], wait: float = 5.0) -> bool:
    """True if SendToDiscord is already running and its window took the files: this launch has nothing left to do.
    The other window may still be starting, so it gets `wait` seconds to appear."""
    if win32.single_instance(f"Local\\{APP}"):
        return False
    deadline = time.monotonic() + wait
    while not win32.forward_files(WINDOW_TITLE, files):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.1)
    return True


def main() -> None:
    files = sys.argv[1:]
    win32.enable_dpi_awareness()
    if hand_over(files):
        return
    root = tk.Tk()
    root.iconbitmap(default=str(resource("sendtodiscord.ico")))
    app = App(root, encode.locate_tools(), CONFIG, files)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
