import unittest

from motion_feature_encoder import encode_motion_windows


def observations(label="walk", count=4):
    return [
        {"sequence_id": "s", "track_id": "p", "frame_index": i,
         "timestamp_seconds": i * 0.5, "x": float(i), "y": float(i * 2),
         "label": label}
        for i in range(count)
    ]


class MotionFeatureEncoderTests(unittest.TestCase):
    def test_creates_fixed_vector_with_coordinates_and_velocity(self):
        result = encode_motion_windows(observations(), frames_per_window=3)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["label"], "walk")
        self.assertEqual(result[0]["feature_count"], 10)
        self.assertEqual(len(result[0]["features"]), 10)

    def test_translation_and_scale_normalization(self):
        rows = observations(count=3)
        shifted = [{**r, "x": r["x"] + 20, "y": r["y"] - 7} for r in rows]
        first = encode_motion_windows(rows, frames_per_window=3)[0]["features"]
        second = encode_motion_windows(shifted, frames_per_window=3)[0]["features"]
        for a, b in zip(first, second):
            self.assertAlmostEqual(a, b)

    def test_skips_windows_with_gaps_or_mixed_labels(self):
        rows = observations(count=4)
        rows[2]["frame_index"] = 8
        self.assertEqual(encode_motion_windows(rows, frames_per_window=3), [])
        rows = observations(count=3)
        rows[2]["label"] = "run"
        self.assertEqual(encode_motion_windows(rows, frames_per_window=3), [])

    def test_keeps_tracks_separate_and_rejects_bad_inputs(self):
        rows = observations(count=3) + [
            {**r, "track_id": "q"} for r in observations(count=3)
        ]
        result = encode_motion_windows(rows, frames_per_window=3)
        self.assertEqual({r["track_id"] for r in result}, {"p", "q"})
        with self.assertRaises(ValueError):
            encode_motion_windows(observations(), frames_per_window=1)
        with self.assertRaises(ValueError):
            encode_motion_windows([{**observations()[0], "label": ""}], frames_per_window=2)


if __name__ == "__main__":
    unittest.main()
