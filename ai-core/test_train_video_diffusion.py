import unittest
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
        model = build_video_conditioned_denoiser(8, 16, 16)
        clean = torch.rand(1, 8, 2, 4, 4)
        cond = torch.rand(1, 16)
        schedule = torch.tensor([0.99, 0.8, 0.5])
        result = m.train_video_diffusion(model, [(clean, cond)], [(clean, cond)],
                                         schedule, epochs=1, device="cpu")
        self.assertEqual(len(result["history"]), 1)
        self.assertFalse(result["video_generation_ready"])

if __name__ == "__main__":
    unittest.main()
