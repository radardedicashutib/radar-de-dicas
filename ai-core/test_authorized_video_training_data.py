import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from authorized_video_training_data import validate_authorized_video_training_manifest


class AuthorizedVideoTrainingDataTests(unittest.TestCase):
    def _manifest(self, root, consent=True, leak=False):
        samples = []
        for split, group in (("train", "session-a"), ("validation", "session-b"), ("test", "session-a" if leak else "session-c")):
            name = split + ".mp4"
            payload = (split + " synthetic placeholder").encode()
            (root / name).write_bytes(payload)
            samples.append({"id": split, "split": split, "media_path": name,
                "sha256": hashlib.sha256(payload).hexdigest(), "media_type": "video",
                "source": "user-authorized capture", "license": "owner permission",
                "consent": consent, "tags": [], "group_id": group})
        path = root / "manifest.json"
        path.write_text(json.dumps({"schema_version": 1, "dataset_id": "test-set", "samples": samples}), encoding="utf-8")
        return path

    def test_accepts_explicit_consent_and_disjoint_groups(self):
        with tempfile.TemporaryDirectory() as directory:
            report = validate_authorized_video_training_manifest(self._manifest(Path(directory)))
            self.assertTrue(report["authorized_metadata"])
            self.assertTrue(report["group_isolated"])
            self.assertEqual(report["sample_count"], 3)

    def test_blocks_missing_consent(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "consentimento"):
                validate_authorized_video_training_manifest(self._manifest(Path(directory), consent=False))

    def test_blocks_group_leakage(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "vazamento"):
                validate_authorized_video_training_manifest(self._manifest(Path(directory), leak=True))


if __name__ == "__main__":
    unittest.main()
