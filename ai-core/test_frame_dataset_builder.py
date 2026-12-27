import hashlib
import tempfile
import unittest
from pathlib import Path
from frame_dataset_builder import build_hashed_frame_records


def png(width=16, height=16):
    data = bytearray(24)
    data[:8] = b"\\x89PNG\\r\\n\\x1a\\n"
    data[8:12] = (13).to_bytes(4, "big")
    data[12:16] = b"IHDR"
    data[16:20] = width.to_bytes(4, "big")
    data[20:24] = height.to_bytes(4, "big")
    return bytes(data)


class FrameDatasetBuilderTests(unittest.TestCase):
    def test_builds_real_file_hashes_after_metadata_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for i in range(2):
                path = Path(folder) / f"{i}.png"
                path.write_bytes(png())
                paths.append(path)
            result = build_hashed_frame_records(paths, expected_count=2)
            self.assertEqual(result["frame_count"], 2)
            self.assertEqual(result["frames"][0]["sha256"], hashlib.sha256(png()).hexdigest())
            self.assertEqual(result["frames"][1]["index"], 1)

    def test_rejects_incomplete_sequence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "0.png"
            path.write_bytes(png())
            with self.assertRaises(ValueError):
                build_hashed_frame_records([path], expected_count=2)


if __name__ == "__main__":
    unittest.main()
