import unittest

from video_clip_sampling import build_clip_sampling_plan


class VideoClipSamplingTests(unittest.TestCase):
    def test_builds_deterministic_non_overlapping_clips(self):
        plan = build_clip_sampling_plan(
            source_frames=240, source_fps=30, target_fps=8,
            clip_seconds=2, stride_seconds=2,
        )
        self.assertEqual(plan.clip_count, 4)
        self.assertEqual(len(plan.frame_indices[0]), 16)
        self.assertEqual(plan.frame_indices, build_clip_sampling_plan(
            source_frames=240, source_fps=30, target_fps=8,
            clip_seconds=2, stride_seconds=2,
        ).frame_indices)

    def test_rejects_source_shorter_than_one_clip(self):
        with self.assertRaises(ValueError):
            build_clip_sampling_plan(
                source_frames=20, source_fps=30, target_fps=8, clip_seconds=2,
            )

    def test_rejects_target_fps_above_source(self):
        with self.assertRaises(ValueError):
            build_clip_sampling_plan(
                source_frames=120, source_fps=8, target_fps=12, clip_seconds=2,
            )

    def test_rejects_non_finite_fps(self):
        with self.assertRaises(ValueError):
            build_clip_sampling_plan(
                source_frames=120, source_fps=float("nan"), target_fps=8,
            )

    def test_rejects_invalid_stride(self):
        with self.assertRaises(ValueError):
            build_clip_sampling_plan(
                source_frames=120, source_fps=30, target_fps=8, stride_seconds=0,
            )


if __name__ == "__main__":
    unittest.main()
