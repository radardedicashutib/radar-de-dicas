import unittest
from motion_baseline import NearestCentroidMotionModel
from motion_confidence_gate import predict_or_abstain


class ConfidenceGateTests(unittest.TestCase):
    def setUp(self):
        self.model=NearestCentroidMotionModel().fit([{"label":"a","features":[0]},{"label":"b","features":[10]}])

    def test_accepts_near_and_abstains_far(self):
        self.assertTrue(predict_or_abstain(self.model,[0.1],1)["accepted"])
        result=predict_or_abstain(self.model,[5],1)
        self.assertFalse(result["accepted"])
        self.assertIsNone(result["output_label"])

    def test_rejects_bad_threshold(self):
        with self.assertRaises(ValueError): predict_or_abstain(self.model,[0],-1)


if __name__ == "__main__": unittest.main()
