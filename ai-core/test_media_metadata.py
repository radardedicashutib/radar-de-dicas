import struct
import tempfile
import unittest
from pathlib import Path

from media_metadata import read_image_metadata


class MediaMetadataTests(unittest.TestCase):
    def write(self, payload):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "image.bin"
        path.write_bytes(payload)
        return path

    def test_reads_png_dimensions(self):
        header = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR"
        path = self.write(header + struct.pack(">II", 1080, 1920) + b"\x08\x06\x00\x00\x00")
        result = read_image_metadata(path)
        self.assertEqual(result["format"], "png")
        self.assertEqual(result["width"], 1080)
        self.assertEqual(result["height"], 1920)
        self.assertEqual(result["aspect_ratio"], 0.5625)

    def test_reads_jpeg_dimensions(self):
        sof = b"\xff\xc0\x00\x11\x08" + struct.pack(">HH", 720, 1280) + b"\x03" + b"\x01\x11\x00\x02\x11\x00\x03\x11\x00"
        path = self.write(b"\xff\xd8" + sof + b"\xff\xd9")
        result = read_image_metadata(path)
        self.assertEqual(result["format"], "jpeg")
        self.assertEqual((result["width"], result["height"]), (1280, 720))

    def test_rejects_unknown_or_truncated_images(self):
        self.assertIsNone(read_image_metadata(self.write(b"not an image")))
        self.assertIsNone(read_image_metadata(self.write(b"\xff\xd8\xff\xc0\x00")))

    def test_missing_file_returns_none(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertIsNone(read_image_metadata(Path(temp) / "missing.png"))


if __name__ == "__main__":
    unittest.main()
