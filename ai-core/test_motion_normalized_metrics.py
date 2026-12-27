import unittest
from motion_metrics import evaluate_predictions
from motion_normalized_metrics import normalized_confusion_matrix


class NormalizedMetricsTests(unittest.TestCase):
    def test_rows_sum_to_one(self):
        metrics=evaluate_predictions([{"label":"a","predicted_label":"a"},
                                      {"label":"a","predicted_label":"b"},
                                      {"label":"b","predicted_label":"b"}])
        normalized=normalized_confusion_matrix(metrics)
        self.assertAlmostEqual(sum(normalized["a"].values()),1)
        self.assertEqual(normalized["a"]["a"],0.5)

    def test_rejects_missing_matrix(self):
        with self.assertRaises(ValueError): normalized_confusion_matrix({})


if __name__ == "__main__": unittest.main()
