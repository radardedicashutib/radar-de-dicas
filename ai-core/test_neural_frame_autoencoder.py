import unittest

import neural_frame_autoencoder as autoencoder


class NeuralFrameAutoencoderTests(unittest.TestCase):
    def test_missing_optional_dependency_is_reported_clearly(self):
        if autoencoder.torch is not None:
            self.skipTest("PyTorch está disponível; os testes de tensor são executados abaixo.")
        with self.assertRaises(autoencoder.NeuralDependencyMissing):
            autoencoder.build_autoencoder()

    @unittest.skipIf(autoencoder.torch is None, "PyTorch é dependência opcional.")
    def test_forward_preserves_frame_dimensions_and_range(self):
        torch = autoencoder.torch
        model = autoencoder.build_autoencoder(latent_channels=16, base_channels=16)
        frames = torch.rand(2, 3, 64, 80)
        reconstructed = model(frames)
        self.assertEqual(tuple(reconstructed.shape), tuple(frames.shape))
        self.assertTrue(bool((reconstructed >= 0).all()))
        self.assertTrue(bool((reconstructed <= 1).all()))
        self.assertTrue(bool(torch.isfinite(autoencoder.reconstruction_loss(reconstructed, frames))))

    @unittest.skipIf(autoencoder.torch is None, "PyTorch é dependência opcional.")
    def test_rejects_invalid_frame_shape_and_range(self):
        torch = autoencoder.torch
        model = autoencoder.build_autoencoder(latent_channels=16, base_channels=16)
        with self.assertRaises(ValueError):
            model(torch.rand(1, 3, 62, 64))
        with self.assertRaises(ValueError):
            model(torch.full((1, 3, 64, 64), 2.0))

    @unittest.skipIf(autoencoder.torch is None, "PyTorch é dependência opcional.")
    def test_rejects_invalid_architecture_channels(self):
        with self.assertRaises(ValueError):
            autoencoder.build_autoencoder(latent_channels=12, base_channels=16)


if __name__ == "__main__":
    unittest.main()
