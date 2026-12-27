import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from dataset_report import build_dataset_report


class DatasetReportTests(unittest.TestCase):
    def test_reports_counts_formats_and_training_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            media = root / "sample.png"
            media.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 20)
            manifest = root / "manifest.json"
            sample = {
                "id": "one",
                "split": "train",
                "media_path": "sample.png",
                "sha256": hashlib.sha256(media.read_bytes()).hexdigest(),
                "media_type": "image",
                "source": "created in-house",
                "license": "owned",
                "consent": True,
                "tags": ["product"],
            }
            manifest.write_text(json.dumps({
                "schema_version": 1, "dataset_id": "demo", "samples": [sample]
            }), encoding="utf-8")

            result = build_dataset_report(manifest)
            self.assertEqual(result["dataset_id"], "demo")
            self.assertEqual(result["sample_count"], 1)
            self.assertEqual(result["split_counts"]["train"], 1)
            self.assertEqual(result["detected_formats"], {"png": 1})
            self.assertTrue(result["manifest_valid"])
            self.assertTrue(result["audit_passed"])
            self.assertTrue(result["training_ready"])

    def test_unconfirmed_consent_blocks_training_readiness(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            media = root / "sample.png"
            media.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 20)
            sample = {
                "id": "one", "split": "train", "media_path": "sample.png",
                "sha256": hashlib.sha256(media.read_bytes()).hexdigest(),
                "media_type": "image", "source": "source", "license": "license",
                "consent": False, "tags": [],
            }
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({
                "schema_version": 1, "dataset_id": "demo", "samples": [sample]
            }), encoding="utf-8")
            result = build_dataset_report(manifest)
            self.assertFalse(result["audit_passed"])
            self.assertFalse(result["training_ready"])


if __name__ == "__main__":
    unittest.main()
