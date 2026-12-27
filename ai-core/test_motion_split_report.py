import unittest
from motion_split_report import build_split_report


class SplitReportTests(unittest.TestCase):
    def test_detects_missing_class_in_partition(self):
        rows=[{"split":"train","label":"walk","group_id":"a"},
              {"split":"train","label":"run","group_id":"b"},
              {"split":"validation","label":"walk","group_id":"c"},
              {"split":"test","label":"walk","group_id":"d"}]
        report=build_split_report(rows)
        self.assertFalse(report["complete_class_coverage"])
        self.assertEqual(report["split_reports"]["test"]["classes_missing_from_split"],["run"])


if __name__ == "__main__": unittest.main()
