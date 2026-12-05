"""Unit tests of encode.py's pure functions: no FFmpeg needed. python -m unittest tests.test_encode"""

import os
import tempfile
import unittest
from pathlib import Path

import encode


class ParseDuration(unittest.TestCase):
    def test_ffprobe_output_to_centiseconds(self):
        self.assertEqual(encode.parse_duration("26.040000"), 2604)

    def test_fraction_with_a_leading_zero_is_not_octal(self):
        self.assertEqual(encode.parse_duration("8.08"), 808)

    def test_whole_seconds_and_truncation(self):
        self.assertEqual(encode.parse_duration("26"), 2600)
        self.assertEqual(encode.parse_duration("1.999"), 199)
        self.assertEqual(encode.parse_duration(" 3.5\r\n"), 350)

    def test_unreadable_values(self):
        for text in ("N/A", "", "abc", "-3.0", "1.2.3", "1e3"):
            with self.subTest(text=text):
                self.assertIsNone(encode.parse_duration(text))


class Tier(unittest.TestCase):
    def test_boundaries(self):
        cases = [
            (4000, (1080, 60)),
            (3999, (1080, 30)),
            (2000, (1080, 30)),
            (1999, (720, 30)),
            (1000, (720, 30)),
            (999, (480, 30)),
            (500, (480, 30)),
            (499, (360, 24)),
        ]
        for video_kbps, expected in cases:
            with self.subTest(video_kbps=video_kbps):
                self.assertEqual(encode.tier(video_kbps), expected)


class Plan(unittest.TestCase):
    def test_short_clip_keeps_1080p60_and_full_audio(self):
        p = encode.plan(1000, 19)  # 10 s
        self.assertEqual(p.video_kbps, 19 * 8388 * 95 // 1000 - 96)
        self.assertEqual((p.max_height, p.fps, p.audio_kbps, p.too_long), (1080, 60, 96, False))

    def test_bigger_limit_means_more_bitrate(self):
        self.assertEqual(encode.plan(60000, 48).video_kbps, 48 * 8388 * 95 // 60000 - 96)

    def test_low_tier_drops_audio_to_64(self):
        p = encode.plan(30000, 19)  # 5 min: 504 kbps total, 408 video
        self.assertEqual(
            (p.video_kbps, p.max_height, p.fps, p.audio_kbps, p.too_long),
            (408, 360, 24, 64, False),
        )

    def test_too_long_floors_video_and_warns(self):
        p = encode.plan(200000, 19)  # 33 min
        self.assertEqual((p.video_kbps, p.audio_kbps, p.max_height, p.too_long), (150, 64, 360, True))

    def test_floor_boundary(self):
        exactly = encode.plan(61500, 19)  # 246 kbps total: the video gets exactly the 150 floor
        self.assertEqual((exactly.video_kbps, exactly.too_long), (150, False))
        below = encode.plan(61700, 19)  # 245 total: 149, raised to 150 and flagged
        self.assertEqual((below.video_kbps, below.too_long), (150, True))

    def test_zero_duration_counts_as_one_centisecond(self):
        self.assertEqual(encode.plan(0, 19).video_kbps, 19 * 8388 * 95 - 96)


class OutputPath(unittest.TestCase):
    def test_beside_the_source_with_suffix(self):
        self.assertEqual(
            encode.output_path(Path(r"C:\v\clip & co (1).mov")),
            Path(r"C:\v\clip & co (1)_discord.mp4"),
        )
        self.assertEqual(encode.output_path(Path(r"C:\v\a.b.mkv")), Path(r"C:\v\a.b_discord.mp4"))


class ParseProgress(unittest.TestCase):
    def test_out_time(self):
        self.assertEqual(encode.parse_progress("out_time_us=1500000\n"), 1500000)

    def test_other_lines(self):
        for line in (
            "out_time_us=N/A",
            "progress=continue",
            "frame=12",
            "",
            "out_time_us=-5",
        ):
            with self.subTest(line=line):
                self.assertIsNone(encode.parse_progress(line))


class FailureReason(unittest.TestCase):
    def test_first_error_without_ffmpegs_prefix(self):
        log = "\n".join(
            [
                "[out#0/null @ 000001b128e5ec00] Output file does not contain any stream",
                "Error opening output file NUL.",
                "Error opening output files: Invalid argument",
                "",
            ]
        )
        self.assertEqual(encode.failure_reason(log, 1), "Output file does not contain any stream")

    def test_plain_first_line(self):
        log = "\n".join(["", "  No space left on device", "more", ""])
        self.assertEqual(encode.failure_reason(log, 1), "No space left on device")

    def test_empty_log(self):
        self.assertEqual(encode.failure_reason("", 3), "FFmpeg stopped with code 3")


class FindTool(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.app = self.root / "app"
        self.onpath = self.root / "onpath"
        self.cwd = self.root / "cwd"
        for d in (self.app, self.onpath, self.cwd):
            d.mkdir()
        self.saved_cwd = os.getcwd()

    def tearDown(self):
        os.chdir(self.saved_cwd)

    def test_beside_the_app_wins(self):
        (self.app / "ffmpeg.exe").touch()
        (self.onpath / "ffmpeg.exe").touch()
        self.assertEqual(
            encode.find_tool("ffmpeg", self.app, str(self.onpath)),
            self.app / "ffmpeg.exe",
        )

    def test_then_path(self):
        (self.onpath / "ffmpeg.exe").touch()
        found = encode.find_tool("ffmpeg", self.app, f";{self.root / 'missing'};{self.onpath}")
        self.assertEqual(found, self.onpath / "ffmpeg.exe")

    def test_never_the_current_folder(self):
        (self.cwd / "ffmpeg.exe").touch()
        os.chdir(self.cwd)
        self.assertIsNone(encode.find_tool("ffmpeg", self.app, f".;cwd;{self.onpath}"))


if __name__ == "__main__":
    unittest.main()
