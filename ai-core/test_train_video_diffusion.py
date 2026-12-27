import tempfile
import unittest
from pathlib import Path

import train_video_diffusion as m


class TestTrainVideoDiffusion(unittest.TestCase):
    def test_invalid_epochs_rejected_before_training(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        with self.assertRaises(ValueError):
            m.train_video_diffusion(None, [], [], torch.ones(4), epochs=0)

    def test_cpu_training_smoke_when_torch_available(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        from video_conditioned_denoiser import build_video_conditioned_denoiser
        from model_checkpoint_io import verify_checkpoint
        model = build_video_conditioned_denoiser(8, 16, 16)
        clean = torch.rand(1, 8, 2, 4, 4)
        cond = torch.rand(1, 16)
        schedule = torch.tensor([0.99, 0.8, 0.5])
        with tempfile.TemporaryDirectory() as directory:
            result = m.train_video_diffusion(
                model, [(clean, cond)], [(clean, cond)], schedule,
                epochs=1, device="cpu", output_directory=directory,
            )
            self.assertEqual(len(result["history"]), 1)
            self.assertFalse(result["video_generation_ready"])
            self.assertTrue(result["checkpoint_saved"])
            self.assertTrue(verify_checkpoint(
                Path(result["checkpoint_path"]), Path(result["manifest_path"])
            ))

    def test_invalid_alpha_schedule_rejected(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        with self.assertRaises(ValueError):
            m.train_video_diffusion(None, [object()], [object()], torch.tensor([0.9, float("nan")]))

    def test_mismatched_training_batch_rejected(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        from video_conditioned_denoiser import build_video_conditioned_denoiser
        model = build_video_conditioned_denoiser(8, 16, 16)
        clean = torch.rand(2, 8, 2, 4, 4)
        condition = torch.rand(1, 16)
        with self.assertRaises(ValueError):
            m.train_video_diffusion(model, [(clean, condition)], [(clean, condition)], torch.tensor([0.9, 0.5]))

    def test_non_tensor_batch_rejected(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        from video_conditioned_denoiser import build_video_conditioned_denoiser
        model = build_video_conditioned_denoiser(8, 16, 16)
        with self.assertRaises(TypeError):
            m.train_video_diffusion(model, [(object(), object())], [(object(), object())], torch.tensor([0.9, 0.5]))

    def test_empty_validation_rejected(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        with self.assertRaises(ValueError):
            m.train_video_diffusion(None, [object()], [], torch.ones(4))


if __name__ == "__main__":
    unittest.main()
