"""encode.encode() with the real, pinned FFmpeg. python -m unittest tests.test_ffmpeg"""

import shutil
import tempfile
import threading
import unittest
from pathlib import Path

import encode
from tests import media


class Encode(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="sendtodiscord-test-"))
        # encode() keeps its pass log under tempfile's folder: point it here to see what is left behind.
        self.temp = self.dir / "temp"
        self.temp.mkdir()
        self.saved_tempdir, tempfile.tempdir = tempfile.tempdir, str(self.temp)
        self.tools = encode.Tools(media.FFMPEG, media.FFPROBE)

    def tearDown(self):
        tempfile.tempdir = self.saved_tempdir
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_encode(self, src, target_mb=19, **kw):
        return encode.encode(src, target_mb, tools=self.tools, **kw)

    def assert_clean(self):
        self.assertEqual(list(self.temp.iterdir()), [], "files left in TEMP")
        self.assertEqual(list(self.dir.glob("*.part")), [], "partial output left")

    def test_large_clip_with_a_hostile_name_fits(self):
        src = media.make_clip(self.dir / "clip & echo INJECTED (1) é!x!.mp4", 20, media.NOISY, "16M")
        self.assertGreater(src.stat().st_size, 19 * 2**20)
        stages = []
        result = self.run_encode(src, on_progress=lambda stage, fraction: stages.append((stage, fraction)))
        self.assertEqual(result.status, "ok", result.message)
        out = self.dir / "clip & echo INJECTED (1) é!x!_discord.mp4"
        self.assertEqual(result.output, out)
        self.assertLessEqual(out.stat().st_size, 19 * 2**20)
        self.assertEqual(result.size, out.stat().st_size)
        self.assertLess(abs(media.duration(out) - media.duration(src)), 0.5)
        self.assertEqual(sorted(media.probe(out, "stream=codec_type")), ["audio", "video"])
        # Progress: both passes, never backwards, ending near the full length.
        self.assertEqual({s for s, _ in stages}, {1, 2})
        self.assertEqual(stages, sorted(set(stages)), "strictly increasing, no repeats")
        self.assertTrue(any(0.05 < f < 0.9 for s, f in stages if s == 1), "intermediate steps, not a jump to the end")
        self.assertGreater(stages[-1][1], 0.9)
        self.assert_clean()

    def test_ampersand_without_space_and_exclamation_marks(self):
        src = media.make_clip(self.dir / "clip&calc&!PATH!.mp4")
        result = self.run_encode(src)
        self.assertEqual(result.status, "ok", result.message)
        self.assertTrue((self.dir / "clip&calc&!PATH!_discord.mp4").is_file())

    def test_unreadable_duration_is_skipped(self):
        raw = self.dir / "raw.h264"
        media.ffmpeg(
            "-f",
            "lavfi",
            "-i",
            media.SMALL,
            "-t",
            "2",
            "-c:v",
            "libx264",
            "-f",
            "h264",
            str(raw),
        )
        result = self.run_encode(raw)
        self.assertEqual((result.status, result.message), ("skipped", "Not a video, or FFmpeg cannot read it"))
        self.assertFalse((self.dir / "raw_discord.mp4").exists())

    def test_failure_leaves_the_older_output_alone(self):
        voice = self.dir / "voice.m4a"  # audio only: there is no video to encode
        media.ffmpeg(
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440",
            "-t",
            "2",
            "-c:a",
            "aac",
            str(voice),
        )
        older = self.dir / "voice_discord.mp4"
        older.write_bytes(b"an earlier good result")
        result = self.run_encode(voice)
        self.assertEqual((result.status, result.message), ("failed", "Output file does not contain any stream"))
        self.assertEqual(older.read_bytes(), b"an earlier good result")
        self.assert_clean()

    def test_cancel_stops_and_cleans_up(self):
        src = media.make_clip(self.dir / "long.mp4", 20, media.NOISY, "16M")
        cancel = threading.Event()
        result = self.run_encode(src, on_progress=lambda stage, fraction: cancel.set(), cancel=cancel)
        self.assertEqual(result.status, "cancelled")
        self.assertFalse((self.dir / "long_discord.mp4").exists())
        self.assert_clean()

    def test_odd_height_is_encoded(self):
        src = media.make_clip(self.dir / "odd.mp4", 2, "testsrc2=size=640x361:rate=30")
        result = self.run_encode(src)
        self.assertEqual(result.status, "ok", result.message)

    def test_shorter_than_a_hundredth_of_a_second(self):
        tiny = self.dir / "tiny.mp4"
        media.ffmpeg("-f", "lavfi", "-i", "testsrc2=size=320x180:rate=1000", "-frames:v", "1", "-c:v", "libx264",
                     str(tiny))  # fmt: skip
        self.assertEqual(encode.parse_duration(media.probe(tiny, "format=duration")[0]), 0)
        result = self.run_encode(tiny)  # must return, not raise
        self.assertIn(result.status, ("ok", "failed"))

    def test_bigger_limit_gives_a_bigger_file(self):
        src = media.make_clip(self.dir / "noisy.mp4", 20, media.NOISY, "16M")
        small = self.run_encode(src, target_mb=10).size
        big = self.run_encode(src, target_mb=19).size
        self.assertLess(small, big)
        self.assertLessEqual(small, 10 * 2**20)


if __name__ == "__main__":
    unittest.main()
