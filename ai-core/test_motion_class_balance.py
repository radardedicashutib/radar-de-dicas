import unittest
from motion_class_balance import class_balance


class ClassBalanceTests(unittest.TestCase):
    def test_reports_counts_and_imbalance(self):
        report = class_balance([{"label":"walk"},{"label":"walk"},{"label":"run"}])
        self.assertEqual(report["class_counts"], {"run":1,"walk":2})
        self.assertEqual(report["imbalance_ratio"], 2)
        self.assertFalse(report["balanced"])

    def test_rejects_empty_and_missing_label(self):
        with self.assertRaises(ValueError): class_balance([])
        with self.assertRaises(ValueError): class_balance([{"label":""}])


if __name__ == "__main__": unittest.main()
