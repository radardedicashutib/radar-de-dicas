import hashlib
import tempfile
import unittest
from pathlib import Path
from asset_integrity import inspect_asset

class AssetIntegrityTests(unittest.TestCase):
    def test_verifies_hash_and_size(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "product.bin"
            path.write_bytes(b"product-reference")
            digest = hashlib.sha256(b"product-reference").hexdigest()
            result = inspect_asset(path, digest)
            self.assertTrue(result["verified"])
            self.assertEqual(result["size_bytes"], 17)

    def test_rejects_changed_or_missing_asset(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "asset.bin"
            path.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                inspect_asset(path, "0" * 64)
            with self.assertRaises(ValueError):
                inspect_asset(Path(folder) / "missing", "0" * 64)

if __name__ == "__main__": unittest.main()
