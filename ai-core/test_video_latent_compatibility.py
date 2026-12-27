import unittest
import video_latent_compatibility as module


class VideoLatentCompatibilityTests(unittest.TestCase):
    def test_round_trip_when_torch_available(self):
        if module.__dict__.get("torch") is None:
            try:
                import torch
            except ImportError:
                self.skipTest("PyTorch opcional")
        import torch
        from neural_clip_autoencoder import build_clip_autoencoder
        model = build_clip_autoencoder(latent_channels=16, base_channels=16)
        clips = torch.rand(1, 3, 3, 32, 40)
        report = module.validate_clip_latent_compatibility(model, clips)
        self.assertTrue(report["compatible"])
        self.assertEqual(report["latent_channels"], 16)
        self.assertEqual(report["decoded_shape"], list(clips.shape))


if __name__ == "__main__":
    unittest.main()
