import unittest
from motion_baseline import NearestCentroidMotionModel
from motion_prediction import predict_with_distances


class MotionPredictionTests(unittest.TestCase):
    def test_returns_nearest_class_and_margin(self):
        model=NearestCentroidMotionModel().fit([{"label":"a","features":[0,0]},{"label":"b","features":[2,2]}])
        result=predict_with_distances(model,[0.2,0.2])
        self.assertEqual(result["predicted_label"],"a")
        self.assertGreater(result["margin"],0)
        self.assertIn("not_probability",result["score_type"])

    def test_rejects_untrained_or_bad_vector(self):
        with self.assertRaises(ValueError): predict_with_distances(NearestCentroidMotionModel(),[0])
        model=NearestCentroidMotionModel().fit([{"label":"a","features":[0]}])
        with self.assertRaises(ValueError): predict_with_distances(model,[float("nan")])


if __name__ == "__main__": unittest.main()
