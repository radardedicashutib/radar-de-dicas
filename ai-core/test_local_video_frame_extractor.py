import tempfile
from types import SimpleNamespace
import unittest
from pathlib import Path
from unittest.mock import patch

from local_video_frame_extractor import build_ffmpeg_extract_command, extract_sampled_frames


class LocalVideoFrameExtractorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "source.mp4"
        self.source.write_bytes(b"not decoded in mocked test")

    def tearDown(self):
        self.temp.cleanup()

    def test_builds_local_select_command(self):
        command = build_ffmpeg_extract_command(ffmpeg="ffmpeg", source_path=self.source,
            output_pattern=self.root / "frame_%06d.png", frame_indices=[0, 4, 8])
        self.assertIn("-nostdin", command)
        self.assertIn("eq(n\\,0)+eq(n\\,4)+eq(n\\,8)", " ".join(command))
        self.assertEqual(command[-1], str(self.root / "frame_%06d.png"))

    def test_rejects_bad_indices_and_pattern(self):
        for indices in ([], [1, 1], [2, 1], [True], [-1]):
            with self.assertRaises(ValueError):
                build_ffmpeg_extract_command(ffmpeg="ffmpeg", source_path=self.source,
                    output_pattern=self.root / "frame_%06d.png", frame_indices=indices)
        with self.assertRaises(ValueError):
            build_ffmpeg_extract_command(ffmpeg="ffmpeg", source_path=self.source,
                output_pattern=self.root / "frame.png", frame_indices=[0])

    def test_rejects_missing_source(self):
        with self.assertRaises(ValueError):
            build_ffmpeg_extract_command(ffmpeg="ffmpeg", source_path=self.root / "missing.mp4",
                output_pattern=self.root / "frame_%06d.png", frame_indices=[0])

    @patch("local_video_frame_extractor.subprocess.run")
    def test_extracts_and_verifies_expected_files(self, run):
        def create_files(command, **kwargs):
            for i in range(2):
                (self.root / f"frame_{i:06d}.png").write_bytes(b"frame")
            return SimpleNamespace(returncode=0, stderr="")
        run.side_effect = create_files
        result = extract_sampled_frames(ffmpeg="ffmpeg", source_path=self.source,
            output_pattern=self.root / "frame_%06d.png", frame_indices=[0, 3])
        self.assertEqual(len(result), 2)
        self.assertTrue(all(Path(p).is_file() for p in result))

    @patch("local_video_frame_extractor.subprocess.run")
    def test_reports_missing_ffmpeg_and_failed_process(self, run):
        run.side_effect = FileNotFoundError()
        with self.assertRaises(RuntimeError):
            extract_sampled_frames(ffmpeg="ffmpeg", source_path=self.source,
                output_pattern=self.root / "frame_%06d.png", frame_indices=[0])
        run.side_effect = None
        run.return_value = SimpleNamespace(returncode=1, stderr="bad input")
        with self.assertRaises(RuntimeError):
            extract_sampled_frames(ffmpeg="ffmpeg", source_path=self.source,
                output_pattern=self.root / "frame_%06d.png", frame_indices=[0])


if __name__ == "__main__":
    unittest.main()
