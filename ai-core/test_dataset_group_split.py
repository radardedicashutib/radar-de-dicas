import unittest

from dataset_group_split import plan_group_splits


class GroupSplitTests(unittest.TestCase):
    def setUp(self):
        self.samples = [
            {"id": "frame-a1", "group_id": "session-a"},
            {"id": "frame-a2", "group_id": "session-a"},
            {"id": "frame-b1", "group_id": "session-b"},
            {"id": "frame-c1", "group_id": "session-c"},
            {"id": "frame-d1", "group_id": "session-d"},
        ]

    def test_same_group_never_crosses_splits(self):
        plan = plan_group_splits(self.samples)
        self.assertEqual(plan.assignments["frame-a1"], plan.assignments["frame-a2"])

    def test_result_is_deterministic_and_order_independent(self):
        first = plan_group_splits(self.samples, seed="fixed")
        second = plan_group_splits(list(reversed(self.samples)), seed="fixed")
        self.assertEqual(first.assignments, second.assignments)
        self.assertEqual(first.group_assignments, second.group_assignments)

    def test_counts_match_sample_assignments(self):
        plan = plan_group_splits(self.samples)
        self.assertEqual(sum(plan.counts.values()), len(self.samples))

    def test_rejects_missing_group_and_duplicate_ids(self):
        with self.assertRaises(ValueError):
            plan_group_splits([{"id": "x"}])
        with self.assertRaises(ValueError):
            plan_group_splits([
                {"id": "x", "group_id": "g"},
                {"id": "x", "group_id": "h"},
            ])

    def test_rejects_invalid_ratios(self):
        with self.assertRaises(ValueError):
            plan_group_splits(self.samples, train=0.7, validation=0.1, test=0.1)


if __name__ == "__main__":
    unittest.main()
