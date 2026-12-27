import hashlib
import tempfile
import unittest
from pathlib import Path
from checkpoint_manifest import verify_checkpoint

class CheckpointManifestTests(unittest.TestCase):
    def test_verifies_checkpoint_hashes(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"weights.bin"; p.write_bytes(b"weights")
            result=verify_checkpoint(folder,{"weights.bin":hashlib.sha256(b"weights").hexdigest()})
            self.assertTrue(result["verified"])
    def test_rejects_tamper_missing_and_escape(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"weights.bin"; p.write_bytes(b"tampered")
            with self.assertRaises(ValueError): verify_checkpoint(folder,{"weights.bin":"0"*64})
            with self.assertRaises(ValueError): verify_checkpoint(folder,{"missing":"0"*64})
            with self.assertRaises(ValueError): verify_checkpoint(folder,{"../outside":"0"*64})
if __name__ == "__main__": unittest.main()
