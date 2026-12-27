import unittest

from video_clip_sampling import build_clip_sampling_plan
from video_preprocess_record import build_preprocess_record


class VideoPreprocessRecordTests(unittest.TestCase):
    def setUp(self):
        self.plan = build_clip_sampling_plan(source_frames=240, source_fps=30)

    def test_builds_deterministic_auditable_record(self):
        args = dict(source_id="clip-001", source_sha256="a" * 64,
                    sampling_plan=self.plan, output_width=576, output_height=1024)
        first = build_preprocess_record(**args)
        second = build_preprocess_record(**args)
        self.assertEqual(first, second)
        self.assertEqual(len(first["record_sha256"]), 64)
        self.assertEqual(first["pixel_format"], "rgb24")

    def test_rejects_bad_hash_and_portrait_ratio(self):
        with self.assertRaises(ValueError):
            build_preprocess_record(source_id="x", source_sha256="bad",
                sampling_plan=self.plan, output_width=576, output_height=1024)
        with self.assertRaises(ValueError):
            build_preprocess_record(source_id="x", source_sha256="a" * 64,
                sampling_plan=self.plan, output_width=720, output_height=1280)

    def test_rejects_empty_id_and_unsupported_format(self):
        with self.assertRaises(ValueError):
            build_preprocess_record(source_id=" ", source_sha256="a" * 64,
                sampling_plan=self.plan, output_width=576, output_height=1024)
        with self.assertRaises(ValueError):
            build_preprocess_record(source_id="x", source_sha256="a" * 64,
                sampling_plan=self.plan, output_width=576, output_height=1024,
                pixel_format="yuv420p")


if __name__ == "__main__":
    unittest.main()
