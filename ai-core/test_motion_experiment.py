import unittest

from motion_experiment import run_motion_experiment


def rows():
    data = []
    for split, group, label, value in [
        ("train", "g1", "still", 0.0), ("train", "g2", "move", 2.0),
        ("validation", "g3", "still", 0.1), ("validation", "g4", "move", 2.1),
        ("test", "g5", "still", 0.2), ("test", "g6", "move", 2.2),
    ]:
        data.append({"sequence_id": group, "track_id": "p", "start_frame": 0,
                     "label": label, "features": (value, value),
                     "split": split, "group_id": group})
    return data


class MotionExperimentTests(unittest.TestCase):
    def test_runs_train_validation_and_held_out_test(self):
        report = run_motion_experiment(rows())
        self.assertEqual(report["split_counts"], {"train": 2, "validation": 2, "test": 2})
        self.assertEqual(report["test_metrics"]["accuracy"], 1.0)
        self.assertFalse(report["generative_video_model"])

    def test_rejects_group_leakage_and_missing_split(self):
        data = rows()
        data[-1]["group_id"] = "g1"
        with self.assertRaises(ValueError):
            run_motion_experiment(data)
        with self.assertRaises(ValueError):
            run_motion_experiment(rows()[:-2])


if __name__ == "__main__":
    unittest.main()
