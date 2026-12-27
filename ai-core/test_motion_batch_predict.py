import unittest
from motion_baseline import NearestCentroidMotionModel
from motion_batch_predict import predict_batch


class BatchPredictTests(unittest.TestCase):
    def test_preserves_order_and_reports_bad_row(self):
        model=NearestCentroidMotionModel().fit([{"label":"a","features":[0]},{"label":"b","features":[2]}])
        result=predict_batch(model,[{"id":"1","features":[0.1]},{"id":"2","features":[float("nan")]}])
        self.assertEqual([r["id"] for r in result],["1","2"])
        self.assertEqual(result[0]["predicted_label"],"a")
        self.assertIsNotNone(result[1]["error"])


if __name__ == "__main__": unittest.main()
