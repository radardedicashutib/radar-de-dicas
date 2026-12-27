import unittest

from local_training_memory_preflight import evaluate_local_training_memory


class LocalTrainingMemoryPreflightTests(unittest.TestCase):
    def test_estimate_within_budget_is_not_training_approval(self):
        report = evaluate_local_training_memory(
            available_memory_mb=8192,
            reserve_memory_mb=2048,
            batch_size=1,
            frames=8,
            width=128,
            height=224,
            latent_channels=8,
            peak_multiplier=2,
        )
        self.assertEqual(report["status"], "estimate_within_memory_budget")
        self.assertFalse(report["ready_to_train"])
        self.assertLessEqual(report["estimated_peak_mb"], report["usable_memory_mb"])

    def test_blocks_estimate_exceeding_usable_memory(self):
        report = evaluate_local_training_memory(
            available_memory_mb=1024,
            reserve_memory_mb=512,
            batch_size=1,
            frames=16,
            width=512,
            height=896,
            latent_channels=32,
            peak_multiplier=64,
        )
        self.assertEqual(report["status"], "blocked_by_memory_estimate")
        self.assertFalse(report["ready_to_train"])

    def test_rejects_invalid_memory_reserve(self):
        with self.assertRaises(ValueError):
            evaluate_local_training_memory(
                available_memory_mb=1024,
                reserve_memory_mb=1024,
                batch_size=1,
                frames=8,
                width=128,
                height=224,
                latent_channels=8,
            )


if __name__ == "__main__":
    unittest.main()
