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

if __name__ == "__main__":
    unittest.main()
