import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from backend_acceptance import run_backend_acceptance


class Adapter:
    ready = True

    def __init__(self, output=b"fake-video"):
        self.output = output
        self.calls = []

    def generate_scene(self, scene, product, reference, *, seed=None):
        self.calls.append((scene, product, reference, seed))
        return self.output


class Validator:
    def __init__(self, error=None):
        self.error = error
        self.calls = []

    def validate(self, output, **kwargs):
        self.calls.append((output, kwargs))
        if self.error:
            raise self.error
        return {
            "codec": "h264", "width": 576, "height": 1024,
            "duration_seconds": 4.0,
        }


class BackendAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.image = Path(self.temp.name) / "product.png"
        self.image.write_bytes(b"image-reference")

    def tearDown(self):
        self.temp.cleanup()

    def test_runs_one_real_scene_and_validates_output(self):
        adapter = Adapter(b"generated-mp4-bytes")
        validator = Validator()
        report = run_backend_acceptance(
            adapter, image_path=str(self.image), prompt="Show the product naturally",
            duration_seconds=4, validator=validator,
        )
        self.assertTrue(report.passed)
        self.assertEqual(adapter.calls[0][2], b"image-reference")
        self.assertEqual(adapter.calls[0][3], 2026)
        self.assertEqual(validator.calls[0][0], b"generated-mp4-bytes")
        self.assertEqual(report.width, 576)
        self.assertEqual(report.height, 1024)

    def test_not_ready_backend_does_not_infer(self):
        adapter = Adapter()
        adapter.ready = False
        report = run_backend_acceptance(
            adapter, image_path=str(self.image), prompt="test", validator=Validator()
        )
        self.assertFalse(report.passed)
        self.assertFalse(report.backend_ready)
        self.assertEqual(adapter.calls, [])

    def test_invalid_media_fails_acceptance(self):
        report = run_backend_acceptance(
            Adapter(), image_path=str(self.image), prompt="test",
            validator=Validator(ValueError("bad output")),
        )
        self.assertFalse(report.passed)
        self.assertIn("ValueError", report.errors[0])

    def test_requires_existing_absolute_image(self):
        with self.assertRaises(ValueError):
            run_backend_acceptance(
                Adapter(), image_path="missing.png", prompt="test", validator=Validator()
            )

    def test_rejects_invalid_duration(self):
        with self.assertRaises(ValueError):
            run_backend_acceptance(
                Adapter(), image_path=str(self.image), prompt="test",
                duration_seconds=1, validator=Validator()
            )


if __name__ == "__main__":
    unittest.main()
