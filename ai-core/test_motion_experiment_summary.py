import json
import tempfile
import unittest
from pathlib import Path
from motion_experiment_summary import export_experiment_summary


class ExperimentSummaryTests(unittest.TestCase):
    def test_exports_json_safe_summary(self):
        data={"split_counts":{"train":2,"validation":1,"test":1},
              "validation_metrics":{"accuracy":1.0},"test_metrics":{"accuracy":0.5},
              "training_kind":"nearest_centroid_baseline","generative_video_model":False,"group_count":4,
              "model":object()}
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"summary.json"
            export_experiment_summary(data,path)
            saved=json.loads(path.read_text())
            self.assertFalse(saved["generative_video_model"])
            self.assertNotIn("model",saved)

    def test_rejects_incomplete_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                export_experiment_summary({},Path(folder)/"summary.json")


if __name__ == "__main__": unittest.main()
