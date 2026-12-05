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
from tkinter import filedialog, messagebox, ttk
from tkinter import font as tkfont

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
    "dark": {"dim": "#a0a0a0", "ok": "#6ccb5f", "warn": "#f5b041", "error": "#ff99a4", "accent": "#57c8ff"},
    "light": {"dim": "#5c5c5c", "ok": "#0f7b0f", "warn": "#9d5d00", "error": "#c42b1c", "accent": "#005fb8"},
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


def reveal_command(path: Path) -> str:
    """Explorer, by its full path, opening the folder with the file selected. One string with the path quoted: as a
    list, Python quotes it only when it holds a space, and Explorer splits /select at a comma. Windows file names
    cannot contain a quote, so the quoting cannot be broken."""
    return f'"{Path(os.environ["SystemRoot"]) / "explorer.exe"}" /select,"{path}"'


def elide(name: str, width: int = 44) -> str:
    """Shorten from the middle, so the start and the extension stay readable."""
    return name if len(name) <= width else f"{name[: width - 13]}…{name[-12:]}"


def resource(name: str) -> Path:
    """A bundled file: in PyInstaller's folder, or in installer\\ when run from the sources."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent / "installer")) / name


class Row:
    """One file in the queue, on two lines: its name, then what is happening to it. On the right: Cancel until it is
    done (beside the progress bar while it encodes), then Show in folder."""

    def __init__(self, parent: ttk.Frame, path: Path, px=round):
        self.path = path
        self.output: Path | None = None
        frame = ttk.Frame(parent, padding=(0, px(8)))
        frame.columnconfigure(0, weight=1)
        self.name = ttk.Label(frame, text=elide(path.name, 64))
        self.status = ttk.Label(frame, text="Waiting", style="Dim.TLabel")
        self.bar = ttk.Progressbar(frame, length=px(160), maximum=100)
        self.reveal = ttk.Button(frame, text="Show in folder", command=self._reveal)
        self.cancel = threading.Event()  # set by Cancel or by closing the window; read by the worker and encode()
        self.cancel_button = ttk.Button(frame, text="Cancel", command=self._cancel)
        self.name.grid(row=0, column=0, sticky="w")
        self.status.grid(row=1, column=0, sticky="w", pady=(px(2), 0))
        frame.pack(fill="x")
        self.gap = px(16)
        self.cancel_button.grid(row=0, column=2, rowspan=2, padx=(px(8), 0))
        ttk.Separator(parent).pack(fill="x")

    def running(self, stage: int, fraction: float) -> None:
        if self.cancel.is_set():  # progress reported before FFmpeg stopped
            return
        percent = round((stage - 1 + fraction) * 50)
        self.status.configure(text=f"Encoding · {percent}% · pass {stage} of 2", style="TLabel")
        self.bar.configure(value=percent)
        self.bar.grid(row=0, column=1, rowspan=2, padx=(self.gap, 0))

    def finished(self, result: encode.Result) -> None:
        self.bar.grid_remove()
        self.cancel_button.grid_remove()
        if result.status == "ok":
            self.output = result.output
            text = f"OK · {result.size / 2**20:.1f} MB"
            if result.too_long:
                text += " · long for this limit, low quality"
            self.status.configure(text=text, style="Warn.TLabel" if result.too_long else "Ok.TLabel")
            self.reveal.grid(row=0, column=1, rowspan=2, padx=(self.gap, 0))
        elif result.status == "skipped":
            self.status.configure(
                text=f"Skipped: {result.message[:1].lower()}{result.message[1:]}", style="Warn.TLabel"
            )
        elif result.status == "cancelled":
            self.status.configure(text="Cancelled", style="Dim.TLabel")
        else:
            self.status.configure(text=f"Failed: {elide(result.message, 80)}", style="Error.TLabel")

    def _cancel(self) -> None:
        self.cancel.set()
        self.bar.grid_remove()
        self.cancel_button.grid_remove()
        self.status.configure(text="Cancelled", style="Dim.TLabel")

    def _reveal(self) -> None:
        subprocess.Popen(reveal_command(self.output))


class App:
    def __init__(self, root: tk.Tk, tools: encode.Tools | None, config: Path, files=(), title: str = WINDOW_TITLE):
        self.root, self.tools, self.config = root, tools, config
        self.rows: list[Row] = []
        self.events: queue.Queue = queue.Queue()  # to the Tk thread, from the worker and from dropped files
        self.jobs: queue.Queue = queue.Queue()  # to the worker
        self.closed = False
        self.pending = 0  # queued or encoding, until the result is shown
        self.target = tk.IntVar(value=load_target(config))
        self._target_mb = self.target.get()  # read by the worker: Tk variables belong to the Tk thread
        self.target.trace_add("write", lambda *_: self._set_target())
        # sv-ttk sizes its fonts in pixels, and so is every size below: all of them follow the screen DPI.
        self.scale = root.winfo_fpixels("1i") / 96
        root.title(title)  # also how a second launch finds this window
        root.geometry(f"{self.px(680)}x{self.px(520)}")
        root.minsize(self.px(560), self.px(420))
        self._build()
        self.hwnd = win32.window_handle(root)
        win32.title_bar(self.hwnd, self.dark)
        self.receiver = win32.FileReceiver(self.hwnd, lambda paths: self.events.put(("add", paths)))
        self.worker = threading.Thread(target=self._work, daemon=True)
        self.worker.start()
        self._poll()
        self.add(files)

    def px(self, n: float) -> int:
        return round(n * self.scale)

    # ─── Layout ───────────────────────────────────────────────────────────────────────────────────────────────

    def _build(self) -> None:
        theme = win32.system_theme()
        sv_ttk.set_theme(theme, root=self.root)
        self.dark = theme == "dark"
        for name in tkfont.names(self.root):
            font = tkfont.nametofont(name, root=self.root)
            if name.startswith("SunValley") and font.cget("size") < 0:  # negative: a size in pixels
                font.configure(size=self.px(font.cget("size")))
        colors = COLORS[theme]
        style = ttk.Style()
        for name, key in (("Dim", "dim"), ("Ok", "ok"), ("Warn", "warn"), ("Error", "error")):
            style.configure(f"{name}.TLabel", foreground=colors[key])
        style.configure("Hint.TLabel", font="SunValleySubtitleFont")
        self.bg = style.lookup("TFrame", "background") or self.root.cget("background")
        self.colors = colors

        outer = ttk.Frame(self.root, padding=(self.px(20), self.px(16), self.px(20), self.px(12)))
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)  # the drop zone fills the window until the first file

        limits = ttk.Frame(outer)
        limits.grid(row=0, column=0, sticky="w")
        ttk.Label(limits, text="Size limit").pack(side="left", padx=(0, self.px(12)))
        for target_mb, label in LIMITS:
            ttk.Radiobutton(limits, text=label, value=target_mb, variable=self.target).pack(
                side="left", padx=(0, self.px(14))
            )

        self.outer = outer
        self.zone = tk.Canvas(outer, height=self.px(170), highlightthickness=0, bg=self.bg)
        self.zone.grid(row=1, column=0, sticky="nsew", pady=self.px(14))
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
        self.root.bind_all("<MouseWheel>", lambda e: self.scroller.yview_scroll(-1 if e.delta > 0 else 1, "units"))

        footer = ttk.Frame(outer)
        footer.grid(row=3, column=0, sticky="ew", pady=(self.px(10), 0))
        ttk.Separator(footer).pack(fill="x", pady=(0, self.px(8)))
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
        # The block, stacked from the widgets' own heights so that it holds at any DPI, then centred.
        u = self.scale
        glyph, gap = self.px(32), self.px(8)
        heights = [self.hint.winfo_reqheight(), self.sub.winfo_reqheight(), self.browse.winfo_reqheight()]
        block = glyph + gap + sum(heights) + self.px(12)
        cx, y = width // 2, max((height - block) // 2, 0)
        cy = y + glyph / 2
        z.create_polygon(cx - 9 * u, cy - 13 * u, cx - 9 * u, cy + 13 * u, cx + 13 * u, cy, fill=c["accent"])
        for side in (-1, 1):
            x0, x1 = cx + side * 30 * u, cx + side * 22 * u
            z.create_line(x0, cy - 9 * u, x1, cy, x0, cy + 9 * u, fill=c["accent"], width=self.px(3), capstyle="round")
        y += glyph + gap
        for widget, h, after in zip((self.hint, self.sub, self.browse), heights, (0, self.px(12), 0)):
            z.create_window(cx, y + h / 2, window=widget)
            y += h + after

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
            row = Row(self.list, Path(p), self.px)
            self.rows.append(row)
            if self.tools is None:
                row.finished(encode.Result("failed", "FFmpeg was not found beside the app or on PATH"))
            else:
                self.pending += 1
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
                if row.cancel.is_set():  # cancelled while it waited: not started
                    result = encode.Result("cancelled", "Cancelled")
                else:
                    result = encode.encode(path, self._target_mb, self.tools, progress, row.cancel)
            except OSError as e:  # e.g. the folder is read-only: this file fails, the queue goes on
                result = encode.Result("failed", e.strerror or str(e))
            except Exception as e:  # a bug must not leave the rest of the queue waiting forever
                result = encode.Result("failed", str(e) or type(e).__name__)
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
                self.pending -= 1
        self._next_poll = self.root.after(100, self._poll)

    @property
    def busy(self) -> bool:
        return self.pending > 0

    def request_close(self) -> None:
        """The window's close button: an encode can take minutes, so ask before throwing it away."""
        if self.busy and not messagebox.askokcancel(
            WINDOW_TITLE, "Encoding is not finished. Stop it and close?", icon="warning", parent=self.root
        ):
            return
        self.close()

    def close(self) -> None:
        """Stop the encode in progress (its .part is removed), drop what is still queued, then close."""
        if self.closed:
            return
        self.closed = True
        self.root.after_cancel(self._next_poll)
        for row in self.rows:
            row.cancel.set()
        while not self.jobs.empty():
            self.jobs.get()
        self.jobs.put(None)
        self.receiver.close()
        self.worker.join(timeout=15)
        self.root.destroy()


def hand_over(files: list[str], wait: float = 5.0, name: str = APP) -> bool:
    """True if SendToDiscord is already running and its window took the files: this launch has nothing left to do.
    The other window may still be starting, so it gets `wait` seconds to appear."""
    if win32.single_instance(f"Local\\{name}"):
        return False
    deadline = time.monotonic() + wait
    while not win32.forward_files(name, files):  # the window title is the app name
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
    root.protocol("WM_DELETE_WINDOW", app.request_close)
    root.mainloop()


if __name__ == "__main__":
    main()
