"""Tests for local pipeline composition and readiness gates."""
import tempfile
import unittest
from pathlib import Path

from local_pipeline_factory import (
    build_local_pipeline,
    build_wan22_supabase_local_pipeline,
)
from safe_download import SafeImageDownloader
from supabase_repository import SupabaseOutboxController


class FakeBackend:
    device = "cuda:0"
    ready = False

    def generate_video(self, **kwargs):
        raise AssertionError("Backend not ready must never infer")


class LocalPipelineFactoryTests(unittest.TestCase):
    def test_missing_backend_keeps_worker_disabled_and_preserves_outbox(self):
        with tempfile.TemporaryDirectory() as model_dir:
            outbox = object()
            components = build_local_pipeline(
                backend=None,
                model_path=model_dir,
                backend_name="Wan2.2-TI2V-5B",
                downloader=SafeImageDownloader(["images.example"]),
                jobs=object(),
                storage=object(),
                outbox=outbox,
            )
            self.assertFalse(components.runtime.ready)
            self.assertFalse(components.generation_worker.ready)
            self.assertIs(components.outbox, outbox)

    def test_unready_backend_is_not_marked_ready(self):
        with tempfile.TemporaryDirectory() as model_dir:
            components = build_local_pipeline(
                backend=FakeBackend(),
                model_path=model_dir,
                backend_name="test-backend",
                downloader=SafeImageDownloader(["images.example"]),
                jobs=object(),
                storage=object(),
                outbox=object(),
            )
            self.assertFalse(components.runtime.ready)
            self.assertFalse(components.generation_worker.ready)

    def test_supabase_factory_wires_private_outbox_without_network_call(self):
        with tempfile.TemporaryDirectory() as root:
            checkout = Path(root) / "wan"
            checkout.mkdir()
            (checkout / "generate.py").write_text("# test entrypoint")
            weights = Path(root) / "weights"
            weights.mkdir()
            components = build_wan22_supabase_local_pipeline(
                project_url="https://project.supabase.co",
                service_role_key="test-only-private-key",
                repo_directory=str(checkout),
                model_path=str(weights),
                device="cuda:0",
                downloader=SafeImageDownloader(["images.example"]),
            )
            self.assertIsInstance(components.outbox, SupabaseOutboxController)
            self.assertIs(components.pipeline.outbox, components.outbox)
            self.assertTrue(components.runtime.ready)


if __name__ == "__main__":
    unittest.main()
