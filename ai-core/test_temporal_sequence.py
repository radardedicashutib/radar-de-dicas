import unittest

from temporal_sequence import validate_sequences


class TemporalSequenceTests(unittest.TestCase):
    def frames(self):
        return [
            {"sequence_id": "clip-a", "frame_index": 0, "timestamp_seconds": 0.0, "width": 720, "height": 1280},
            {"sequence_id": "clip-a", "frame_index": 1, "timestamp_seconds": 0.04, "width": 720, "height": 1280},
            {"sequence_id": "clip-a", "frame_index": 2, "timestamp_seconds": 0.08, "width": 720, "height": 1280},
        ]

    def test_accepts_ordered_consistent_sequence(self):
        report = validate_sequences(self.frames())
        self.assertTrue(report.valid)
        self.assertEqual(report.sequence_count, 1)
        self.assertEqual(report.valid_sequence_count, 1)

    def test_rejects_duplicate_index_and_timestamp_regression(self):
        frames = self.frames()
        frames[2]["frame_index"] = 1
        frames[2]["timestamp_seconds"] = 0.01
        report = validate_sequences(frames)
        codes = {issue.code for issue in report.issues}
        self.assertIn("duplicate_frame_index", codes)
        self.assertIn("non_monotonic_timestamps", codes)

    def test_rejects_frame_gap_and_dimension_change(self):
        frames = self.frames()
        frames[2]["frame_index"] = 4
        frames[2]["width"] = 1080
        report = validate_sequences(frames)
        codes = {issue.code for issue in report.issues}
        self.assertIn("frame_index_gap", codes)
        self.assertIn("inconsistent_dimensions", codes)

    def test_rejects_invalid_metadata_and_missing_sequence(self):
        frames = self.frames()
        frames[0]["width"] = 0
        frames.append({"frame_index": 0})
        report = validate_sequences(frames)
        codes = {issue.code for issue in report.issues}
        self.assertIn("invalid_frame_metadata", codes)
        self.assertIn("missing_sequence_id", codes)

    def test_empty_input_is_valid(self):
        report = validate_sequences([])
        self.assertTrue(report.valid)
        self.assertEqual(report.frame_count, 0)


if __name__ == "__main__":
    unittest.main()
