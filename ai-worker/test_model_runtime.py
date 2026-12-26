import tempfile
import unittest
from pathlib import Path

from model_runtime import LocalModelNotReady, LocalVideoRuntime
from worker import ProductRequest, SceneRequest


class FakeBackend:
    device = "cuda:0"

    def __init__(self):
        self.calls = []

    def generate_video(self, **kwargs):
        self.calls.append(kwargs)
        return b"local-scene-video"


class LocalVideoRuntimeTests(unittest.TestCase):
    def test_without_backend_is_not_ready_and_does_not_fake_video(self):
        runtime = LocalVideoRuntime(
            backend=None, model_path="/models/video", backend_name="local-model"
        )
        self.assertFalse(runtime.health.ready)
        self.assertFalse(runtime.ready)
        with self.assertRaises(LocalModelNotReady):
            runtime.generate_scene(
                SceneRequest("Cena realista", 5),
                ProductRequest("Produto", None),
                b"reference-image",
            )

    def test_requires_absolute_existing_model_directory(self):
        backend = FakeBackend()
        runtime = LocalVideoRuntime(
            backend=backend, model_path="relative/model", backend_name="local-model"
        )
        self.assertFalse(runtime.health.ready)

    def test_calls_local_backend_with_vertical_dimensions_and_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            backend = FakeBackend()
            runtime = LocalVideoRuntime(
                backend=backend, model_path=directory, backend_name="project-local"
            )
            result = runtime.generate_scene(
                SceneRequest("Pessoa demonstra o produto", 5),
                ProductRequest("Produto", None),
                b"reference-image",
                seed=42,
            )
        self.assertTrue(runtime.health.ready)
        self.assertTrue(runtime.ready)
        self.assertEqual(result, b"local-scene-video")
        self.assertEqual(backend.calls[0]["width"], 576)
        self.assertEqual(backend.calls[0]["height"], 1024)
        self.assertEqual(backend.calls[0]["reference_image"], b"reference-image")
        self.assertEqual(backend.calls[0]["seed"], 42)

    def test_rejects_empty_reference_and_invalid_seed(self):
        with tempfile.TemporaryDirectory() as directory:
            runtime = LocalVideoRuntime(
                backend=FakeBackend(), model_path=directory, backend_name="project-local"
            )
            with self.assertRaises(ValueError):
                runtime.generate_scene(
                    SceneRequest("Cena", 5), ProductRequest("Produto", None), b""
                )
            with self.assertRaises(ValueError):
                runtime.generate_scene(
                    SceneRequest("Cena", 5), ProductRequest("Produto", None),
                    b"reference", seed=-1,
                )


if __name__ == "__main__":
    unittest.main()
