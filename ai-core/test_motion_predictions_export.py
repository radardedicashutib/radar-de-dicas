import json
import tempfile
import unittest
from pathlib import Path
from motion_baseline import NearestCentroidMotionModel
from motion_predictions_export import export_predictions


class PredictionExportTests(unittest.TestCase):
    def test_writes_deterministic_jsonl_rows(self):
        model=NearestCentroidMotionModel().fit([{"label":"x","features":[0]},{"label":"y","features":[2]}])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"predictions.jsonl"
            count=export_predictions(model,[{"id":"1","label":"x","features":[0.1]}],path)
            self.assertEqual(count,1)
            self.assertEqual(json.loads(path.read_text())["predicted_label"],"x")

    def test_rejects_empty_examples(self):
        model=NearestCentroidMotionModel().fit([{"label":"x","features":[0]}])
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError): export_predictions(model,[],Path(folder)/"x.jsonl")


if __name__ == "__main__": unittest.main()
