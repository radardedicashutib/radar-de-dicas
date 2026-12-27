import hashlib
import tempfile
import unittest
from pathlib import Path
from frame_file_hash import sha256_file


class FrameFileHashTests(unittest.TestCase):
    def test_streaming_hash_matches_reference(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "frame.bin"
            data = b"frame-content-" * 100
            path.write_bytes(data)
            result = sha256_file(path, chunk_size=17)
            self.assertEqual(result["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(result["size_bytes"], len(data))

    def test_rejects_missing_empty_and_bad_chunk(self):
        with tempfile.TemporaryDirectory() as folder:
            missing = Path(folder) / "missing"
            with self.assertRaises(ValueError):
                sha256_file(missing)
            empty = Path(folder) / "empty"
            empty.write_bytes(b"")
            with self.assertRaises(ValueError):
                sha256_file(empty)
            valid = Path(folder) / "valid"
            valid.write_bytes(b"x")
            with self.assertRaises(ValueError):
                sha256_file(valid, chunk_size=0)


if __name__ == "__main__":
    unittest.main()
