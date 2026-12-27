import tempfile
import unittest
from pathlib import Path

from media_probe import detect_media_format, validate_media_signature


class MediaProbeTests(unittest.TestCase):
    def check_bytes(self, payload, media_type):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.dat"
            path.write_bytes(payload)
            return validate_media_signature(path, media_type)

    def test_detects_supported_image_signatures(self):
        self.assertEqual(self.check_bytes(b"\xff\xd8\xff" + b"0" * 20, "image"), (True, "jpeg"))
        self.assertEqual(self.check_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 20, "image"), (True, "png"))
        self.assertEqual(self.check_bytes(b"RIFF" + b"0" * 4 + b"WEBP" + b"0" * 16, "image"), (True, "webp"))

    def test_detects_supported_video_signatures(self):
        self.assertEqual(self.check_bytes(b"\x00\x00\x00\x18ftypisom" + b"0" * 16, "video"), (True, "mp4"))
        self.assertEqual(self.check_bytes(b"\x1a\x45\xdf\xa3" + b"0" * 20, "video"), (True, "webm"))

    def test_rejects_mismatch_and_unknown_signature(self):
        ok, message = self.check_bytes(b"\xff\xd8\xff" + b"0" * 20, "video")
        self.assertFalse(ok)
        self.assertIn("declarado como video", message)
        ok, _ = self.check_bytes(b"not a media file", "image")
        self.assertFalse(ok)

    def test_rejects_unknown_declared_type(self):
        ok, message = self.check_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 20, "audio")
        self.assertFalse(ok)
        self.assertIn("image ou video", message)

    def test_missing_file_is_not_recognized(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertIsNone(detect_media_format(Path(temp) / "missing"))


if __name__ == "__main__":
    unittest.main()
