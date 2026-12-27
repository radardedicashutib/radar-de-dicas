import unittest

from temporal_clip_builder import build_temporal_clips


class TemporalClipBuilderTests(unittest.TestCase):
    def make_frames(self, sequence="seq-a", count=10, interval=0.04):
        return [
            {"id": f"{sequence}-{i}", "sequence_id": sequence,
             "frame_index": i, "timestamp_seconds": i * interval}
            for i in range(count)
        ]

    def test_builds_ordered_overlapping_windows(self):
        clips = build_temporal_clips(self.make_frames(), frames_per_clip=4, stride=2)
        self.assertEqual(len(clips), 4)
        self.assertEqual(clips[0].frame_ids, ("seq-a-0", "seq-a-1", "seq-a-2", "seq-a-3"))
        self.assertEqual(clips[1].frame_ids[0], "seq-a-2")

    def test_keeps_sequences_separate(self):
        frames = self.make_frames("a", 5) + self.make_frames("b", 5)
        clips = build_temporal_clips(frames, frames_per_clip=3, stride=2)
        self.assertEqual({clip.sequence_id for clip in clips}, {"a", "b"})

    def test_skips_windows_with_timestamp_gap_or_index_gap(self):
        frames = self.make_frames(count=6)
        frames[3]["timestamp_seconds"] = 2.0
        frames[4]["frame_index"] = 8
        clips = build_temporal_clips(frames, frames_per_clip=3, stride=1)
        self.assertTrue(all(clip.end_seconds < 2.0 for clip in clips))

    def test_rejects_duplicate_ids_and_bad_parameters(self):
        frames = self.make_frames(count=4)
        frames[1]["id"] = frames[0]["id"]
        with self.assertRaises(ValueError):
            build_temporal_clips(frames, frames_per_clip=2)
        with self.assertRaises(ValueError):
            build_temporal_clips(self.make_frames(), frames_per_clip=1)
        with self.assertRaises(ValueError):
            build_temporal_clips(self.make_frames(), stride=0)


if __name__ == "__main__":
    unittest.main()
