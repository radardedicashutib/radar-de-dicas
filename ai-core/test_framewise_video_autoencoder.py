import unittest

from framewise_video_autoencoder import FramewiseVideoAutoencoder
from neural_frame_autoencoder import torch, build_autoencoder


@unittest.skipIf(torch is None, "PyTorch opcional não instalado")
class TestFramewiseVideoAutoencoder(unittest.TestCase):
    def test_encode_decode_preserves_video_contract(self):
        model = build_autoencoder(latent_channels=16, base_channels=16).eval()
        adapter = FramewiseVideoAutoencoder(model)
        video = torch.rand(2, 3, 3, 64, 80)
        with torch.no_grad():
            latent = adapter.encode(video)
            decoded = adapter.decode(latent)
        self.assertEqual(tuple(latent.shape), (2, 16, 3, 8, 10))
        self.assertEqual(tuple(decoded.shape), (2, 3, 3, 64, 80))
        self.assertTrue(bool(torch.isfinite(decoded).all()))

    def test_rejects_wrong_video_layout(self):
        model = build_autoencoder(latent_channels=16, base_channels=16)
        adapter = FramewiseVideoAutoencoder(model)
        with self.assertRaises(ValueError):
            adapter.encode(torch.rand(1, 4, 2, 64, 64))


if __name__ == "__main__":
    unittest.main()
