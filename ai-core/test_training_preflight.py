"""Contract tests for local frame-autoencoder dataset preflight."""
import unittest

try:
    import torch
except ImportError:
    torch = None

from training_preflight import TrainingPreflightError, validate_frame_autoencoder_dataset


@unittest.skipIf(torch is None, "PyTorch opcional")
class TrainingPreflightTests(unittest.TestCase):
    def setUp(self):
        self.train = [torch.rand(2, 3, 32, 32)]
        self.validation = [torch.rand(1, 3, 32, 32)]

    def test_accepts_disjoint_normalized_sources(self):
        result = validate_frame_autoencoder_dataset(
            self.train, self.validation,
            train_source_ids=["session-a"], validation_source_ids=["session-b"],
        )
        self.assertEqual(result["status"], "preflight-passed")
        self.assertFalse(result["training_performed"])
        self.assertEqual(result["train_batch_count"], 1)

    def test_rejects_source_overlap(self):
        with self.assertRaises(TrainingPreflightError):
            validate_frame_autoencoder_dataset(
                self.train, self.validation,
                train_source_ids=["same-session"], validation_source_ids=["same-session"],
            )

    def test_rejects_non_rgb_batch(self):
        with self.assertRaises(TrainingPreflightError):
            validate_frame_autoencoder_dataset(
                [torch.rand(1, 1, 32, 32)], self.validation,
                train_source_ids=["a"], validation_source_ids=["b"],
            )

    def test_rejects_out_of_range_pixels(self):
        with self.assertRaises(TrainingPreflightError):
            validate_frame_autoencoder_dataset(
                [torch.full((1, 3, 32, 32), 1.2)], self.validation,
                train_source_ids=["a"], validation_source_ids=["b"],
            )

    def test_rejects_non_finite_pixels(self):
        bad = torch.rand(1, 3, 32, 32)
        bad[0, 0, 0, 0] = float("nan")
        with self.assertRaises(TrainingPreflightError):
            validate_frame_autoencoder_dataset(
                [bad], self.validation,
                train_source_ids=["a"], validation_source_ids=["b"],
            )


if __name__ == "__main__":
    unittest.main()
