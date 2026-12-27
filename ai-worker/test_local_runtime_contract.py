import tempfile
import unittest
from pathlib import Path
from local_runtime_contract import LocalRuntimeConfig, validate_local_runtime

class LocalRuntimeContractTests(unittest.TestCase):
    def test_accepts_complete_local_artifacts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "weights.bin").write_bytes(b"weights")
            (root / "config.json").write_text("{}")
            result = validate_local_runtime(LocalRuntimeConfig(folder, "weights.bin", "config.json"))
            self.assertEqual(result["runtime"], "self_hosted_local")

    def test_rejects_missing_and_path_escape(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                validate_local_runtime(LocalRuntimeConfig(folder, "weights.bin", "config.json"))
            root = Path(folder)
            (root / "weights.bin").write_bytes(b"x")
            (root / "config.json").write_text("{}")
            with self.assertRaises(ValueError):
                validate_local_runtime(LocalRuntimeConfig(folder, "../outside", "config.json"))

if __name__ == "__main__": unittest.main()
