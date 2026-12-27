import unittest
from motion_baseline import NearestCentroidMotionModel
from motion_validation_threshold import select_distance_threshold


class ValidationThresholdTests(unittest.TestCase):
    def test_selects_threshold_from_validation_distances(self):
        model=NearestCentroidMotionModel().fit([{"label":"a","features":[0]}])
        result=select_distance_threshold(model,[{"features":[0.1]},{"features":[1.0]}],0.5)
        self.assertAlmostEqual(result["threshold"],0.01)
        self.assertEqual(result["selection_split"],"validation")

    def test_rejects_empty_validation(self):
        model=NearestCentroidMotionModel().fit([{"label":"a","features":[0]}])
        with self.assertRaises(ValueError): select_distance_threshold(model,[],0.9)


if __name__ == "__main__": unittest.main()
