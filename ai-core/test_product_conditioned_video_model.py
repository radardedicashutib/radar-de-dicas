import unittest
import product_conditioned_video_model as module


class ProductConditionedVideoModelTests(unittest.TestCase):
    def test_dependency_guard_or_joint_forward_and_gradients(self):
        if module.torch is None:
            with self.assertRaises(module.NeuralDependencyMissing):
                module.build_product_conditioned_video_model(vocab_size=32)
            return
        torch = module.torch
        model = module.build_product_conditioned_video_model(
            vocab_size=32, latent_channels=8, text_dim=8, image_dim=8,
            condition_dim=16, hidden_channels=8, max_length=8,
        )
        latent = torch.randn(2, 8, 3, 4, 4, requires_grad=True)
        tokens = torch.tensor([[1, 4, 7, 0], [1, 8, 9, 2]], dtype=torch.long)
        image = torch.rand(2, 3, 32, 32, requires_grad=True)
        timesteps = torch.tensor([3, 7], dtype=torch.long)
        prediction = model(latent, tokens, image, timesteps)
        self.assertEqual(tuple(prediction.shape), tuple(latent.shape))
        self.assertTrue(bool(torch.isfinite(prediction).all()))
        prediction.square().mean().backward()
        self.assertIsNotNone(image.grad)
        registered = list(model.parameters())
        self.assertTrue(any(parameter is model.conditioning.image_encoder.features[0].weight for parameter in registered))
        self.assertTrue(bool(torch.isfinite(image.grad).all()))

    def test_rejects_misaligned_batch_before_encoder(self):
        if module.torch is None:
            self.skipTest("PyTorch opcional não instalado")
        torch = module.torch
        model = module.build_product_conditioned_video_model(
            vocab_size=16, latent_channels=8, text_dim=8, image_dim=8,
            condition_dim=16, hidden_channels=8, max_length=8,
        )
        with self.assertRaisesRegex(ValueError, "lote"):
            model(torch.randn(2, 8, 3, 4, 4),
                  torch.ones(1, 4, dtype=torch.long),
                  torch.rand(2, 3, 32, 32),
                  torch.tensor([1, 2], dtype=torch.long))


if __name__ == "__main__":
    unittest.main()
