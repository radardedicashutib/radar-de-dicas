import json
import tempfile
import unittest
from pathlib import Path

from motion_baseline import NearestCentroidMotionModel
from motion_model_io import load_model, save_model


class MotionModelIOTests(unittest.TestCase):
    def model(self):
        return NearestCentroidMotionModel().fit([
            {"label": "still", "features": (0.0, 0.0)},
            {"label": "move", "features": (1.0, 1.0)},
        ])

    def test_round_trip_preserves_predictions(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "model.json"
            original = self.model()
            save_model(original, path)
            loaded = load_model(path)
            self.assertEqual(loaded.predict_one((0.1, 0.1)), original.predict_one((0.1, 0.1)))
            self.assertEqual(loaded.feature_size, 2)

    def test_rejects_invalid_artifact_schema_and_vector(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            path.write_text(json.dumps({"schema_version": 1, "model_type": "nearest_centroid_motion",
                                        "feature_size": 2, "centroids": {"x": [1]}}))
            with self.assertRaises(ValueError):
                load_model(path)
            path.write_text(json.dumps({"schema_version": 99}))
            with self.assertRaises(ValueError):
                load_model(path)

    def test_rejects_export_of_untrained_model(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                save_model(NearestCentroidMotionModel(), Path(folder) / "model.json")


if __name__ == "__main__":
    unittest.main()
