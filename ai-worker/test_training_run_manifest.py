import unittest
from training_run_manifest import build_training_manifest

class TrainingRunManifestTests(unittest.TestCase):
    def test_builds_deterministic_training_record(self):
        args=dict(config={"epochs":2,"seed":9},dataset_sha256="a"*64,
                  code_revision="abc123",started_at="2026-12-27T10:00:00Z")
        self.assertEqual(build_training_manifest(**args),build_training_manifest(**args))
    def test_rejects_missing_metadata(self):
        with self.assertRaises(ValueError):
            build_training_manifest(config={},dataset_sha256="a"*64,code_revision="abc",started_at="now")
        with self.assertRaises(ValueError):
            build_training_manifest(config={"epochs":1},dataset_sha256="bad",code_revision="abc",started_at="now")
if __name__ == "__main__": unittest.main()
