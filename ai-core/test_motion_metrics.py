import unittest

from motion_metrics import evaluate_predictions


class MotionMetricsTests(unittest.TestCase):
    def test_calculates_accuracy_and_class_metrics(self):
        report = evaluate_predictions([
            {"label": "walk", "predicted_label": "walk"},
            {"label": "walk", "predicted_label": "run"},
            {"label": "run", "predicted_label": "run"},
        ])
        self.assertAlmostEqual(report["accuracy"], 2 / 3)
        self.assertEqual(report["sample_count"], 3)
        self.assertAlmostEqual(report["classes"]["walk"]["recall"], 0.5)
        self.assertEqual(report["confusion_matrix"]["walk"]["run"], 1)

    def test_rejects_empty_or_malformed_results(self):
        with self.assertRaises(ValueError):
            evaluate_predictions([])
        with self.assertRaises(ValueError):
            evaluate_predictions([{"label": "walk"}])


if __name__ == "__main__":
    unittest.main()
