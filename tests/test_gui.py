"""The window, driven the way a user drives it: files dropped on it (a real WM_DROPFILES), files forwarded by a second
launch (WM_COPYDATA), the size limit, the queue. The window stays withdrawn: nothing shows on screen.
python -m unittest tests.test_gui"""

import ctypes
import json
import os
import shutil
import tempfile
import time
import tkinter as tk
import unittest
import uuid
from ctypes import wintypes
from pathlib import Path

import encode
import sendtodiscord
import win32
from tests import media

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
kernel32.GlobalAlloc.argtypes = (wintypes.UINT, ctypes.c_size_t)
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalLock.argtypes = (wintypes.HGLOBAL,)
kernel32.GlobalUnlock.argtypes = (wintypes.HGLOBAL,)
user32.PostMessageW.argtypes = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
WM_DROPFILES = 0x0233


def drop_files(hwnd: int, paths: list[Path]) -> None:
    """What Explorer posts when files are dropped: a DROPFILES header followed by the wide paths, double-NUL ended."""
    header = 20  # DWORD pFiles, POINT pt, BOOL fNC, BOOL fWide
    names = ("\0".join(str(p) for p in paths) + "\0\0").encode("utf-16-le")
    handle = kernel32.GlobalAlloc(0x0042, header + len(names))  # GMEM_MOVEABLE | GMEM_ZEROINIT
    data = kernel32.GlobalLock(handle)
    ctypes.memmove(data, ctypes.byref(ctypes.c_uint32(header)), 4)
    ctypes.memmove(data + 16, ctypes.byref(ctypes.c_uint32(1)), 4)  # fWide
    ctypes.memmove(data + header, names, len(names))
    kernel32.GlobalUnlock(handle)
    user32.PostMessageW(hwnd, WM_DROPFILES, handle, 0)  # the window frees it with DragFinish


class Window(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="sendtodiscord-gui-"))
        self.config = self.dir / "config" / "config.json"
        self.root = tk.Tk()
        self.root.withdraw()
        # A title of its own: an installed SendToDiscord left open must never receive the test files.
        self.title = f"SendToDiscord test {uuid.uuid4()}"
        self.app = sendtodiscord.App(
            self.root, encode.Tools(media.FFMPEG, media.FFPROBE), self.config, title=self.title
        )
        self.root.update()

    def tearDown(self):
        self.app.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def pump_until(self, condition, seconds=60):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            self.root.update()
            if condition():
                return
            time.sleep(0.05)
        self.fail("timed out")

    def statuses(self):
        return [row.status.cget("text") for row in self.app.rows]

    def test_empty_window_teaches_what_to_do(self):
        self.assertEqual(self.app.rows, [])
        self.assertFalse(self.app.busy)
        self.assertIn("Drop videos here", self.app.hint.cget("text"))
        self.assertIn("created by logblast", self.app.credits.cget("text").lower())

    def test_dropped_files_are_queued_and_compressed(self):
        a = media.make_clip(self.dir / "clip&calc&.mp4")
        b = media.make_clip(self.dir / "second (1).mp4")
        drop_files(self.app.hwnd, [a, b])
        self.pump_until(lambda: len(self.app.rows) == 2 and all(s.startswith("OK") for s in self.statuses()))
        self.assertEqual([row.name.cget("text") for row in self.app.rows], ["clip&calc&.mp4", "second (1).mp4"])
        self.assertTrue((self.dir / "clip&calc&_discord.mp4").is_file())
        self.assertTrue(all(row.reveal.winfo_manager() for row in self.app.rows), "Show in folder is offered")

    def test_a_second_launch_forwards_its_files(self):
        clip = media.make_clip(self.dir / "forwarded.mp4")
        self.assertTrue(win32.forward_files(self.title, [str(clip)]))
        self.pump_until(lambda: self.statuses() and self.statuses()[0].startswith("OK"))

    def test_forwarding_fails_when_no_window_takes_the_files(self):
        # Another top-level window with the same title (a message box, an Explorer folder named SendToDiscord) must
        # not swallow them: the second launch then opens its own window instead of losing the files.
        decoy = tk.Toplevel(self.root)
        decoy.title(self.title)
        decoy.withdraw()
        self.receiver_off()
        self.assertFalse(win32.forward_files(self.title, [str(self.dir / "x.mp4")]))
        decoy.destroy()

    def receiver_off(self):
        self.app.receiver.close()
        self.app.receiver.close = lambda: None  # tearDown closes the app, which closes it again

    def test_busy_as_soon_as_a_file_is_queued(self):
        clip = media.make_clip(self.dir / "queued.mp4")
        self.app.add([str(clip)])
        self.assertTrue(self.app.busy, "no window between queueing and the first progress report")
        self.pump_until(lambda: self.statuses()[0].startswith("OK"))
        self.assertFalse(self.app.busy)

    def test_a_crash_in_one_encode_does_not_stop_the_queue(self):
        clips = [media.make_clip(self.dir / f"{n}.mp4") for n in ("first", "second")]
        real = encode.encode

        def boom(path, *args):
            if path.name == "first.mp4":
                raise ValueError("unexpected")
            return real(path, *args)

        encode.encode = boom
        try:
            self.app.add([str(c) for c in clips])
            self.pump_until(lambda: len(self.statuses()) == 2 and not self.app.busy)
        finally:
            encode.encode = real
        self.assertEqual(self.statuses()[0], "Failed: unexpected")
        self.assertTrue(self.statuses()[1].startswith("OK"))

    def test_a_second_launch_hands_over_and_ends(self):
        clip = media.make_clip(self.dir / "second launch.mp4")
        sendtodiscord.hand_over([], wait=0, name=self.title)  # this process is the first instance, as the window's
        self.assertTrue(sendtodiscord.hand_over([str(clip)], wait=2, name=self.title), "a second launch finds it")
        self.pump_until(lambda: self.statuses() and self.statuses()[0].startswith("OK"))

    def test_unreadable_file_says_why(self):
        junk = self.dir / "notes.txt"
        junk.write_text("not a video", encoding="utf-8")
        self.app.add([str(junk)])
        self.pump_until(lambda: self.statuses() == ["Skipped: not a video, or FFmpeg cannot read it"])
        self.assertFalse(self.app.rows[0].reveal.winfo_manager(), "nothing to show")

    def test_size_limit_is_remembered(self):
        self.app.target.set(48)
        self.root.update()
        self.assertEqual(json.loads(self.config.read_text(encoding="utf-8")), {"target_mb": 48})
        self.assertEqual(sendtodiscord.load_target(self.config), 48)

    def test_bad_saved_limit_falls_back_to_free(self):
        self.config.parent.mkdir(parents=True, exist_ok=True)
        for saved in ('{"target_mb": 7}', "not json", '{"target_mb": "48"}'):
            with self.subTest(saved=saved):
                self.config.write_text(saved, encoding="utf-8")
                self.assertEqual(sendtodiscord.load_target(self.config), 19)

    def test_show_in_folder_selects_the_file(self):
        # One string, the path quoted even without spaces: Explorer splits /select at commas otherwise. Explorer by its
        # full path, never one found in the current folder.
        explorer = Path(os.environ["SystemRoot"]) / "explorer.exe"
        self.assertEqual(
            sendtodiscord.reveal_command(Path(r"C:\v\a,b_discord.mp4")),
            f'"{explorer}" /select,"C:\\v\\a,b_discord.mp4"',
        )

    def test_cancel_a_waiting_video(self):
        big = media.make_clip(self.dir / "long.mp4", 20, media.NOISY, "16M")
        waiting = media.make_clip(self.dir / "waiting.mp4")
        after = media.make_clip(self.dir / "after.mp4")
        self.app.add([str(big), str(waiting), str(after)])
        self.assertTrue(self.app.rows[1].cancel_button.winfo_manager(), "a waiting video can be cancelled")
        self.app.rows[1].cancel_button.invoke()
        self.assertEqual(self.statuses()[1], "Cancelled")
        self.assertFalse(self.app.rows[1].cancel_button.winfo_manager())
        self.app.rows[0].cancel_button.invoke()  # the long one too, so the test does not wait for it
        self.pump_until(lambda: not self.app.busy)
        self.assertFalse((self.dir / "waiting_discord.mp4").exists())
        self.assertTrue(self.statuses()[2].startswith("OK"), "the video after it is still compressed")

    def test_cancel_the_video_being_encoded(self):
        big = media.make_clip(self.dir / "long.mp4", 20, media.NOISY, "16M")
        older = self.dir / "long_discord.mp4"
        older.write_bytes(b"an earlier result")
        nxt = media.make_clip(self.dir / "next.mp4")
        self.app.add([str(big), str(nxt)])
        self.pump_until(lambda: self.statuses()[0].startswith("Encoding"))
        self.assertTrue(self.app.rows[0].cancel_button.winfo_manager(), "Cancel sits beside the progress bar")
        self.app.rows[0].cancel_button.invoke()
        self.pump_until(lambda: not self.app.busy)
        self.assertEqual(self.statuses()[0], "Cancelled")
        self.assertEqual(older.read_bytes(), b"an earlier result")
        self.assertEqual(list(self.dir.glob("*.part")), [])
        self.assertTrue(self.statuses()[1].startswith("OK"), "the next video starts")
        self.assertFalse(any(row.cancel_button.winfo_manager() for row in self.app.rows), "no Cancel on finished rows")

    def test_closing_during_an_encode_stops_it_cleanly(self):
        big = media.make_clip(self.dir / "long.mp4", 20, media.NOISY, "16M")
        self.app.add([str(big)])
        self.pump_until(lambda: self.statuses()[0].startswith("Encoding"))
        self.assertTrue(self.app.busy, "closing now would lose work: the close button asks first")
        self.app.close()
        self.assertFalse((self.dir / "long_discord.mp4").exists())
        self.assertEqual(list(self.dir.glob("*.part")), [])


if __name__ == "__main__":
    unittest.main()
