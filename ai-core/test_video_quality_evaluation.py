import unittest
import video_quality_evaluation as module


class VideoQualityEvaluationTests(unittest.TestCase):
    def test_perfect_reference_and_static_clip(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        reference = torch.rand(1, 3, 8, 8)
        clip = reference.unsqueeze(2).repeat(1, 1, 3, 1, 1)
        masks = torch.ones(1, 1, 3, 8, 8)
        result = module.evaluate_product_fidelity_and_temporal_continuity(clip, reference, product_masks=masks)
        self.assertAlmostEqual(result["product_roi_mae"], 0.0, places=6)
        self.assertAlmostEqual(result["temporal_frame_delta_mae"], 0.0, places=6)
        self.assertIn("not-semantic", result["metric_scope"])

    def test_requires_aligned_product_mask(self):
        try:
            import torch
        except ImportError:
            self.skipTest("PyTorch opcional")
        with self.assertRaisesRegex(ValueError, "máscaras"):
            module.evaluate_product_fidelity_and_temporal_continuity(
                torch.rand(1, 3, 2, 8, 8), torch.rand(1, 3, 8, 8)
            )


if __name__ == "__main__":
    unittest.main()
