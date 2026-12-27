import unittest

from video_training_memory_estimator import estimate_video_training_memory_mb


class VideoTrainingMemoryEstimatorTests(unittest.TestCase):
    def test_returns_reproducible_tensor_estimate(self):
        result = estimate_video_training_memory_mb(
            batch_size=1,
            frames=16,
            width=256,
            height=448,
            latent_channels=32,
        )
        self.assertEqual(result["latent_shape_bcthw"], "[1,32,16,56,32]")
        self.assertGreater(result["estimated_peak_mb"], result["latent_tensor_mb"])
        self.assertIn("não garantia", result["warning"])

    def test_rejects_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            estimate_video_training_memory_mb(
                batch_size=0, frames=16, width=256, height=448,
                latent_channels=32,
            )

    def test_rejects_excessive_peak_multiplier(self):
        with self.assertRaises(ValueError):
            estimate_video_training_memory_mb(
                batch_size=1, frames=16, width=256, height=448,
                latent_channels=32, peak_multiplier=100,
            )


if __name__ == "__main__":
    unittest.main()
