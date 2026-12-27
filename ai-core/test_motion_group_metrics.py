import unittest
from motion_group_metrics import evaluate_by_group


class GroupMetricsTests(unittest.TestCase):
    def test_reports_each_group_and_worst_accuracy(self):
        rows=[{"group_id":"one","label":"a","predicted_label":"a"},
              {"group_id":"two","label":"a","predicted_label":"b"}]
        report=evaluate_by_group(rows)
        self.assertEqual(report["group_count"],2)
        self.assertEqual(report["worst_group_accuracy"],0)

    def test_rejects_missing_group(self):
        with self.assertRaises(ValueError):
            evaluate_by_group([{"label":"a","predicted_label":"a"}])


if __name__ == "__main__": unittest.main()
