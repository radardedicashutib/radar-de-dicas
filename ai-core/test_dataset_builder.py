import unittest

from dataset_builder import apply_split_plan, plan_splits


class DatasetBuilderTests(unittest.TestCase):
    def test_assignments_are_deterministic_and_order_independent(self):
        first = plan_splits(["a", "b", "c", "d"], seed="fixed")
        second = plan_splits(["d", "c", "b", "a"], seed="fixed")
        self.assertEqual(first.assignments, second.assignments)

    def test_every_sample_is_assigned_once(self):
        ids = [f"sample-{i}" for i in range(100)]
        plan = plan_splits(ids)
        self.assertEqual(sum(plan.counts.values()), len(ids))
        self.assertEqual(set(plan.assignments), set(ids))

    def test_rejects_duplicate_ids_and_bad_ratios(self):
        with self.assertRaises(ValueError):
            plan_splits(["same", "same"])
        with self.assertRaises(ValueError):
            plan_splits(["a"], train=0.8, validation=0.3, test=0.1)

    def test_apply_returns_copies_and_preserves_input(self):
        rows = [{"id": "one", "split": "test", "label": "product"}]
        plan = plan_splits(["one"], train=0.8, validation=0.1, test=0.1)
        result = apply_split_plan(rows, plan)
        self.assertEqual(rows[0]["split"], "test")
        self.assertEqual(result[0]["split"], plan.assignments["one"])
        self.assertIsNot(rows[0], result[0])

    def test_apply_rejects_missing_or_duplicate_rows(self):
        plan = plan_splits(["one", "two"])
        with self.assertRaises(ValueError):
            apply_split_plan([{"id": "one"}], plan)
        with self.assertRaises(ValueError):
            apply_split_plan([{"id": "one"}, {"id": "one"}], plan)


if __name__ == "__main__":
    unittest.main()
