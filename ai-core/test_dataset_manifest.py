import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from dataset_manifest import validate_manifest


class DatasetManifestTests(unittest.TestCase):
    def test_valid_manifest_and_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            media = root / "sample.bin"
            media.write_bytes(b"owned sample")
            manifest = {
                "schema_version": 1,
                "dataset_id": "demo-v1",
                "samples": [{
                    "id": "sample-1", "split": "train",
                    "media_path": "sample.bin",
                    "sha256": hashlib.sha256(b"owned sample").hexdigest(),
                    "media_type": "image", "source": "project-created",
                    "license": "project-owned", "consent": True, "tags": ["demo"]
                }]
            }
            file = root / "manifest.json"
            file.write_text(json.dumps(manifest), encoding="utf-8")
            report = validate_manifest(file)
            self.assertTrue(report.valid)
            self.assertEqual(report.split_counts["train"], 1)

    def test_detects_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "sample.bin").write_bytes(b"changed")
            manifest = {
                "schema_version": 1, "dataset_id": "demo",
                "samples": [{
                    "id": "a", "split": "train", "media_path": "sample.bin",
                    "sha256": "0" * 64, "media_type": "image",
                    "source": "test", "license": "test", "consent": True, "tags": []
                }]
            }
            file = root / "manifest.json"
            file.write_text(json.dumps(manifest), encoding="utf-8")
            self.assertFalse(validate_manifest(file).valid)

    def test_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = {
                "schema_version": 1, "dataset_id": "demo",
                "samples": [{
                    "id": "a", "split": "train", "media_path": "../outside",
                    "sha256": "0" * 64, "media_type": "image",
                    "source": "test", "license": "test", "consent": True, "tags": []
                }]
            }
            file = root / "manifest.json"
            file.write_text(json.dumps(manifest), encoding="utf-8")
            report = validate_manifest(file)
            self.assertFalse(report.valid)
            self.assertIn("fora da pasta", report.issues[0].message)


if __name__ == "__main__":
    unittest.main()
