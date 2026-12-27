import unittest
import product_conditioning_runtime as m


class TestProductConditioningRuntime(unittest.TestCase):
    def test_missing_dependency_or_integrated_shapes(self):
        try:
            import torch
        except ImportError:
            with self.assertRaises(Exception):
                m.build_product_conditioning_runtime(vocab_size=32)
            return
        runtime = m.build_product_conditioning_runtime(vocab_size=32)
        tokens = torch.tensor([[1, 4, 7, 0], [1, 8, 9, 2]], dtype=torch.long)
        image = torch.rand(2, 3, 64, 64)
        condition = runtime(tokens, image)
        self.assertEqual(tuple(condition.shape), (2, 256))
        self.assertTrue(bool(torch.isfinite(condition).all()))
        self.assertIsInstance(runtime, torch.nn.Module)
        self.assertGreater(sum(parameter.numel() for parameter in runtime.parameters()), 0)

    def test_forward_hooks_and_training_mode_use_native_module_lifecycle(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional não instalado")
        runtime = m.build_product_conditioning_runtime(
            vocab_size=16, text_dim=8, image_dim=8, condition_dim=16, max_length=8
        )
        observed = []
        runtime.register_forward_hook(lambda _module, _inputs, output: observed.append(tuple(output.shape)))
        runtime.eval()
        self.assertFalse(runtime.training)
        tokens = torch.tensor([[1, 2, 3]], dtype=torch.long)
        image = torch.rand(1, 3, 32, 32)
        runtime(tokens, image)
        self.assertEqual(observed, [(1, 16)])
        runtime.train()
        self.assertTrue(runtime.training)


if __name__ == "__main__":
    unittest.main()
