import tempfile
import unittest
from pathlib import Path
from extracted_frame_validator import validate_extracted_frames


def png(width=16, height=16):
    data = bytearray(24)
    data[:8] = b"\x89PNG\r\n\x1a\n"
    data[8:12] = (13).to_bytes(4, "big")
    data[12:16] = b"IHDR"
    data[16:20] = width.to_bytes(4, "big")
    data[20:24] = height.to_bytes(4, "big")
    return bytes(data)


class ExtractedFrameValidatorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_accepts_consistent_extracted_frames(self):
        paths = []
        for i in range(3):
            path = self.root / f"{i}.png"
            path.write_bytes(png())
            paths.append(path)
        result = validate_extracted_frames(paths, expected_count=3, expected_width=16, expected_height=16)
        self.assertEqual((result["frame_count"], result["width"], result["height"]), (3, 16, 16))

    def test_rejects_count_missing_and_bad_file(self):
        path = self.root / "one.png"
        path.write_bytes(png())
        with self.assertRaises(ValueError):
            validate_extracted_frames([path], expected_count=2)
        with self.assertRaises(ValueError):
            validate_extracted_frames([self.root / "missing.png"], expected_count=1)
        bad = self.root / "bad.png"
        bad.write_bytes(b"not png")
        with self.assertRaises(ValueError):
            validate_extracted_frames([bad], expected_count=1)

    def test_rejects_inconsistent_dimensions(self):
        a, b = self.root / "a.png", self.root / "b.png"
        a.write_bytes(png(16, 16))
        b.write_bytes(png(32, 16))
        with self.assertRaises(ValueError):
            validate_extracted_frames([a, b], expected_count=2)


if __name__ == "__main__":
    unittest.main()
