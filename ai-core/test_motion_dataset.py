import unittest

from motion_dataset import validate_motion_examples


class MotionDatasetTests(unittest.TestCase):
    def example(self, **changes):
        row = {"sequence_id": "s", "track_id": "p", "start_frame": 0,
               "label": "walk", "features": (0.1, 0.2, 0.3)}
        row.update(changes)
        return row

    def test_accepts_consistent_numeric_examples(self):
        report = validate_motion_examples([self.example(), self.example(track_id="q")])
        self.assertTrue(report["valid"])
        self.assertEqual(report["feature_size"], 3)
        self.assertEqual(report["class_counts"], {"walk": 2})

    def test_rejects_mixed_vector_sizes_and_nonfinite_values(self):
        report = validate_motion_examples([
            self.example(), self.example(track_id="q", features=(1.0, 2.0)),
            self.example(track_id="r", features=(float("nan"), 1.0, 2.0)),
        ])
        self.assertFalse(report["valid"])
        self.assertTrue(any("tamanho" in issue for issue in report["issues"]))
        self.assertTrue(any("não finito" in issue for issue in report["issues"]))

    def test_rejects_missing_label_and_duplicate_example(self):
        row = self.example()
        report = validate_motion_examples([row, row, self.example(track_id="q", label="")])
        self.assertFalse(report["valid"])
        self.assertTrue(any("duplicado" in issue for issue in report["issues"]))
        self.assertTrue(any("label ausente" in issue for issue in report["issues"]))


if __name__ == "__main__":
    unittest.main()
