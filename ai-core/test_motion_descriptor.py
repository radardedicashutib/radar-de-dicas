import unittest

from motion_descriptor import describe_motion


class MotionDescriptorTests(unittest.TestCase):
    def test_calculates_displacement_velocity_and_acceleration(self):
        rows = [
            {"sequence_id": "s", "track_id": "person", "frame_index": 0,
             "timestamp_seconds": 0.0, "x": 0.0, "y": 0.0},
            {"sequence_id": "s", "track_id": "person", "frame_index": 1,
             "timestamp_seconds": 1.0, "x": 3.0, "y": 4.0},
            {"sequence_id": "s", "track_id": "person", "frame_index": 2,
             "timestamp_seconds": 2.0, "x": 6.0, "y": 4.0},
        ]
        report = describe_motion(rows)[0]
        self.assertEqual(report.step_count, 2)
        self.assertAlmostEqual(report.steps[0].displacement, 5.0)
        self.assertAlmostEqual(report.steps[0].speed, 5.0)
        self.assertAlmostEqual(report.steps[1].speed, 3.0)
        self.assertAlmostEqual(report.steps[1].acceleration, 4.0)
        self.assertAlmostEqual(report.average_speed, 4.0)

    def test_sorts_frames_and_keeps_tracks_separate(self):
        rows = [
            {"sequence_id": "s", "track_id": "b", "frame_index": 1,
             "timestamp_seconds": 1, "x": 2, "y": 0},
            {"sequence_id": "s", "track_id": "a", "frame_index": 0,
             "timestamp_seconds": 0, "x": 0, "y": 0},
            {"sequence_id": "s", "track_id": "b", "frame_index": 0,
             "timestamp_seconds": 0, "x": 0, "y": 0},
        ]
        reports = describe_motion(rows)
        self.assertEqual([r.track_id for r in reports], ["a", "b"])
        self.assertEqual(reports[1].steps[0].speed, 2.0)

    def test_filters_low_confidence_observations(self):
        rows = [
            {"sequence_id": "s", "track_id": "p", "frame_index": 0,
             "timestamp_seconds": 0, "x": 0, "y": 0, "confidence": 0.2},
            {"sequence_id": "s", "track_id": "p", "frame_index": 1,
             "timestamp_seconds": 1, "x": 9, "y": 9, "confidence": 0.9},
        ]
        report = describe_motion(rows, minimum_confidence=0.5)[0]\n        self.assertEqual(report.step_count, 0)\n        self.assertEqual(report.average_speed, 0.0)

    def test_rejects_duplicate_frame_and_non_increasing_time(self):
        base = {"sequence_id": "s", "track_id": "p", "frame_index": 0,
                "timestamp_seconds": 0, "x": 0, "y": 0}
        with self.assertRaises(ValueError):
            describe_motion([base, dict(base)])
        with self.assertRaises(ValueError):
            describe_motion([base, {**base, "frame_index": 1,
                                    "timestamp_seconds": 0}])

    def test_rejects_invalid_confidence_and_coordinates(self):
        base = {"sequence_id": "s", "track_id": "p", "frame_index": 0,
                "timestamp_seconds": 0, "x": 0, "y": 0}
        with self.assertRaises(ValueError):
            describe_motion([base], minimum_confidence=1.5)
        with self.assertRaises(ValueError):
            describe_motion([{**base, "x": float("nan")}])


if __name__ == "__main__":
    unittest.main()
