import unittest

from video_clip_contract import VideoClipSpec, validate_clip_spec


class VideoClipContractTests(unittest.TestCase):
    def test_portrait(self):
        self.assertEqual(validate_clip_spec(VideoClipSpec(16, 720, 1280, 24)).frames, 16)

    def test_landscape(self):
        self.assertEqual(validate_clip_spec(VideoClipSpec(16, 1280, 720, 30)).width, 1280)

    def test_rejects_bad_ratio(self):
        with self.assertRaises(ValueError):
            validate_clip_spec(VideoClipSpec(16, 700, 1200, 24))

    def test_rejects_non_finite_fps(self):
        for fps in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(fps=fps), self.assertRaises(ValueError):
                validate_clip_spec(VideoClipSpec(16, 720, 1280, fps))

    def test_rejects_boolean_dimensions(self):
        with self.assertRaises(ValueError):
            validate_clip_spec(VideoClipSpec(True, 720, 1280, 24))

    def test_rejects_boolean_fps(self):
        with self.assertRaises(ValueError):
            validate_clip_spec(VideoClipSpec(16, 720, 1280, True))


if __name__ == "__main__":
    unittest.main()
