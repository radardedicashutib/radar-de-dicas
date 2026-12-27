"""Tests for loading locally trained denoiser weights safely."""
import tempfile
import unittest
from pathlib import Path

try:
    import torch
except ImportError:
    torch = None


@unittest.skipIf(torch is None, "PyTorch opcional")
class TrainedVideoDenoiserTests(unittest.TestCase):
    def test_loads_verified_local_state_dict(self):
        from video_conditioned_denoiser import build_video_conditioned_denoiser
        from model_checkpoint_io import write_checkpoint_manifest
        from trained_video_denoiser import load_trained_video_denoiser

        model = build_video_conditioned_denoiser(8, 16, 16)
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "denoiser.pt"
            manifest = Path(directory) / "denoiser.json"
            torch.save(model.state_dict(), checkpoint)
            write_checkpoint_manifest(
                checkpoint, manifest,
                model_id="test-denoiser", model_version="test",
                architecture="video-conditioned-denoiser",
            )
            loaded = load_trained_video_denoiser(
                checkpoint, manifest, latent_channels=8,
                condition_dim=16, hidden_channels=16,
            )
            self.assertFalse(loaded.training)
            sample = torch.rand(1, 8, 2, 4, 4)
            condition = torch.rand(1, 16)
            timesteps = torch.tensor([1])
            self.assertEqual(loaded(sample, condition, timesteps).shape, sample.shape)

    def test_rejects_modified_checkpoint(self):
        from video_conditioned_denoiser import build_video_conditioned_denoiser
        from model_checkpoint_io import write_checkpoint_manifest
        from trained_video_denoiser import load_trained_video_denoiser
        from video_checkpoint_loader import CheckpointRejected

        model = build_video_conditioned_denoiser(8, 16, 16)
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "denoiser.pt"
            manifest = Path(directory) / "denoiser.json"
            torch.save(model.state_dict(), checkpoint)
            write_checkpoint_manifest(
                checkpoint, manifest,
                model_id="test-denoiser", model_version="test",
                architecture="video-conditioned-denoiser",
            )
            checkpoint.write_bytes(checkpoint.read_bytes() + b"tamper")
            with self.assertRaises(CheckpointRejected):
                load_trained_video_denoiser(
                    checkpoint, manifest, latent_channels=8,
                    condition_dim=16, hidden_channels=16,
                )


if __name__ == "__main__":
    unittest.main()
