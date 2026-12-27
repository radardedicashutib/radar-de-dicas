import unittest

from motion_experiment import run_motion_experiment
from motion_model_card import build_motion_model_card


class MotionModelCardTests(unittest.TestCase):
    def test_builds_card_with_use_and_limitations(self):
        rows = []
        for split, group, label, value in [
            ("train", "a", "still", 0.0), ("train", "b", "move", 2.0),
            ("validation", "c", "still", 0.1), ("validation", "d", "move", 2.1),
            ("test", "e", "still", 0.2), ("test", "f", "move", 2.2),
        ]:
            rows.append({"sequence_id": group, "track_id": "p", "start_frame": 0,
                         "label": label, "features": (value, value),
                         "split": split, "group_id": group})
        card = build_motion_model_card(run_motion_experiment(rows))
        self.assertEqual(card["test_accuracy"], 1.0)
        self.assertIn("geração de vídeo", card["not_intended_for"])

    def test_rejects_unrecognized_experiment(self):
        with self.assertRaises(ValueError):
            build_motion_model_card({})


if __name__ == "__main__":
    unittest.main()
