import unittest

from video_tensor_contract import validate_pixel_range, validate_video_tensor_shape


class VideoTensorContractTests(unittest.TestCase):
    def test_accepts_canonical_rgb_batch(self):
        self.assertEqual(validate_video_tensor_shape((2, 3, 16, 576, 1024),
            batch_size=2, frames=16, height=576, width=1024), (2, 3, 16, 576, 1024))

    def test_rejects_wrong_layout_or_dimensions(self):
        with self.assertRaises(ValueError):
            validate_video_tensor_shape((2, 16, 3, 576, 1024),
                batch_size=2, frames=16, height=576, width=1024)
        with self.assertRaises(ValueError):
            validate_video_tensor_shape((1, 3, 16, 576, 1024),
                batch_size=2, frames=16, height=576, width=1024)

    def test_rejects_boolean_dimensions(self):
        with self.assertRaises(ValueError):
            validate_video_tensor_shape((True, 3, 16, 576, 1024),
                batch_size=1, frames=16, height=576, width=1024)

    def test_accepts_normalized_pixel_range(self):
        self.assertEqual(validate_pixel_range(minimum=0, maximum=1),
            {"minimum": 0.0, "maximum": 1.0})

    def test_rejects_nonfinite_or_out_of_range_pixels(self):
        with self.assertRaises(ValueError):
            validate_pixel_range(minimum=0, maximum=float("nan"))
        with self.assertRaises(ValueError):
            validate_pixel_range(minimum=-0.01, maximum=1)
        with self.assertRaises(ValueError):
            validate_pixel_range(minimum=0, maximum=1, finite=False)


if __name__ == "__main__":
    unittest.main()
