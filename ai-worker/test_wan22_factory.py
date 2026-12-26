"""Tests for composing the official Wan2.2 CLI with the local backend."""
import tempfile
import unittest
from pathlib import Path

from local_pipeline_factory import build_wan22_backend, build_wan22_local_pipeline
from wan22_cli import Wan22CliPipeline
from wan22_backend import Wan22TI2V5BBackend


class Wan22FactoryTests(unittest.TestCase):
    def test_builds_backend_with_cli_and_model_directory(self):
        with tempfile.TemporaryDirectory() as root:
            checkout = Path(root) / "wan"
            checkout.mkdir()
            (checkout / "generate.py").write_text("# installed official entrypoint")
            weights = Path(root) / "weights"
            weights.mkdir()
            backend = build_wan22_backend(
                repo_directory=str(checkout),
                model_path=str(weights),
                device="cuda:0",
                python_executable="python3",
                timeout_seconds=900,
                frame_rate=16,
            )
            self.assertIsInstance(backend, Wan22TI2V5BBackend)
            self.assertIsInstance(backend.pipeline, Wan22CliPipeline)
            self.assertTrue(backend.ready)
            self.assertEqual(backend.device, "cuda:0")
            self.assertEqual(backend.model_directory, weights)

    def test_fails_closed_when_official_checkout_is_missing(self):
        with tempfile.TemporaryDirectory() as root:
            weights = Path(root) / "weights"
            weights.mkdir()
            with self.assertRaises(ValueError):
                build_wan22_backend(
                    repo_directory=str(Path(root) / "missing"),
                    model_path=str(weights),
                    device="cuda:0",
                )


if __name__ == "__main__":
    unittest.main()


    def test_builds_complete_ready_local_worker_pipeline(self):
        with tempfile.TemporaryDirectory() as root:
            checkout = Path(root) / "wan"
            checkout.mkdir()
            (checkout / "generate.py").write_text("# installed official entrypoint")
            weights = Path(root) / "weights"
            weights.mkdir()
            components = build_wan22_local_pipeline(
                repo_directory=str(checkout),
                model_path=str(weights),
                device="cuda:0",
                downloader=object(),
                jobs=object(),
                storage=object(),
                outbox=object(),
            )
            self.assertTrue(components.runtime.ready)
            self.assertTrue(components.generation_worker.ready)
            self.assertIs(components.model_adapter.runtime, components.runtime)
            self.assertIsNotNone(components.pipeline)

    def test_complete_pipeline_stays_not_ready_without_model_weights(self):
        with tempfile.TemporaryDirectory() as root:
            checkout = Path(root) / "wan"
            checkout.mkdir()
            (checkout / "generate.py").write_text("# installed official entrypoint")
            components = build_wan22_local_pipeline(
                repo_directory=str(checkout),
                model_path=str(Path(root) / "missing-weights"),
                device="cuda:0",
                downloader=object(),
                jobs=object(),
                storage=object(),
                outbox=object(),
            )
            self.assertFalse(components.runtime.ready)
            self.assertFalse(components.generation_worker.ready)
