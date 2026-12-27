import unittest

from motion_baseline import NearestCentroidMotionModel


class MotionBaselineTests(unittest.TestCase):
    def test_learns_and_predicts_separated_classes(self):
        train = [
            {"label": "still", "features": (0.0, 0.0)},
            {"label": "still", "features": (0.1, 0.0)},
            {"label": "move", "features": (2.0, 2.0)},
            {"label": "move", "features": (2.1, 2.0)},
        ]
        model = NearestCentroidMotionModel().fit(train)
        self.assertEqual(model.predict_one((0.05, 0.0)), "still")
        self.assertEqual(model.predict_one((2.05, 2.0)), "move")

    def test_rejects_empty_or_inconsistent_training_data(self):
        model = NearestCentroidMotionModel()
        with self.assertRaises(ValueError):
            model.fit([])
        with self.assertRaises(ValueError):
            model.fit([{"label": "a", "features": (1,)},
                       {"label": "b", "features": (1, 2)}])

    def test_requires_training_and_valid_prediction_vector(self):
        model = NearestCentroidMotionModel()
        with self.assertRaises(RuntimeError):
            model.predict_one((1.0,))
        model.fit([{"label": "a", "features": (1.0, 2.0)}])
        with self.assertRaises(ValueError):
            model.predict_one((1.0,))


if __name__ == "__main__":
    unittest.main()
