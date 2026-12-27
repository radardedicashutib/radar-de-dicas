import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from mp4_acceptance import validate_real_mp4, Mp4AcceptanceError


class Mp4AcceptanceTests(unittest.TestCase):
    def test_rejects_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(Mp4AcceptanceError):
                validate_real_mp4(Path(directory) / "missing.mp4")

    @patch("mp4_acceptance.shutil.which", return_value="/usr/bin/ffprobe")
    @patch("mp4_acceptance.subprocess.run")
    def test_accepts_probe_verified_mp4_metadata(self, run, which):
        run.return_value = Mock(returncode=0, stdout=json.dumps({
            "streams": [{"codec_name": "h264", "width": 720, "height": 1280,
                         "nb_frames": "48", "avg_frame_rate": "24/1"}],
            "format": {"duration": "2.0", "size": "12345"},
        }))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.mp4"
            path.write_bytes(b"mp4-placeholder-for-mocked-ffprobe")
            result = validate_real_mp4(path, expected_width=720, expected_height=1280)
            self.assertTrue(result["valid"])
            self.assertEqual(result["codec"], "h264")
            self.assertEqual(result["frames"], 48)

    @patch("mp4_acceptance.shutil.which", return_value="/usr/bin/ffprobe")
    @patch("mp4_acceptance.subprocess.run")
    def test_rejects_invalid_video_metadata(self, run, which):
        run.return_value = Mock(returncode=1, stdout="", stderr="invalid")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.mp4"
            path.write_bytes(b"not-real-video")
            with self.assertRaises(Mp4AcceptanceError):
                validate_real_mp4(path)


if __name__ == "__main__":
    unittest.main()
