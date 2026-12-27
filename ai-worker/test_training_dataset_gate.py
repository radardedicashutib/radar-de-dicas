import json
import tempfile
import unittest
from pathlib import Path
from training_dataset_gate import validate_training_dataset_manifest

class TrainingDatasetGateTests(unittest.TestCase):
    def write(self, folder, samples):
        p=Path(folder)/"manifest.json"; p.write_text(json.dumps({"samples":samples})); return p
    def sample(self, id, split="train"):
        return {"id":id,"consent":True,"license":"owned","split":split}
    def test_accepts_authorized_dataset(self):
        with tempfile.TemporaryDirectory() as folder:
            p=self.write(folder,[self.sample("a"),self.sample("b","validation"),self.sample("c","test")])
            result=validate_training_dataset_manifest(p,min_samples=3)
            self.assertTrue(result["ready"]); self.assertEqual(result["sample_count"],3)
    def test_rejects_missing_consent_license_or_small_dataset(self):
        with tempfile.TemporaryDirectory() as folder:
            p=self.write(folder,[self.sample("a")])
            with self.assertRaises(ValueError): validate_training_dataset_manifest(p,min_samples=2)
            p=self.write(folder,[{"id":"a","consent":False,"license":"x","split":"train"}])
            with self.assertRaises(ValueError): validate_training_dataset_manifest(p,min_samples=1)
    def test_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as folder:
            p=self.write(folder,[self.sample("a"),self.sample("a")])
            with self.assertRaises(ValueError): validate_training_dataset_manifest(p,min_samples=2)
if __name__ == "__main__": unittest.main()
