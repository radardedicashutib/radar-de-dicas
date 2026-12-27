import unittest
from compute_budget import ComputeBudget, validate_compute_budget

class ComputeBudgetTests(unittest.TestCase):
    def test_accepts_request_within_local_budget(self):
        result=validate_compute_budget(frames=300,width=576,height=1024,estimated_memory_mb=4096)
        self.assertTrue(result["within_budget"])
    def test_rejects_excessive_memory_and_resolution(self):
        with self.assertRaises(ValueError):
            validate_compute_budget(frames=300,width=576,height=1024,estimated_memory_mb=9000)
        with self.assertRaises(ValueError):
            validate_compute_budget(frames=300,width=1920,height=1080,estimated_memory_mb=4096)
    def test_rejects_boolean_or_nonpositive_values(self):
        with self.assertRaises(ValueError):
            validate_compute_budget(frames=True,width=576,height=1024,estimated_memory_mb=100)
if __name__ == "__main__": unittest.main()
