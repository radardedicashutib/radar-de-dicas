import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from runtime_preflight import run_preflight


MANIFEST = {
    "model_id": "project-local-video-model",
    "model_version": "0.1",
    "weights_file": "weights.bin",
    "weights_sha256": "",
    "license": "License to be reviewed",
    "license_reviewed": True,
    "supports_image_to_video": True,
    "supports_portrait": True,
}


class RuntimePreflightTests(unittest.TestCase):
    def test_reports_ready_for_backend_validation_when_all_declared_checks_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            weights = b"test-weights"
            (root / "weights.bin").write_bytes(weights)
            manifest = dict(MANIFEST, weights_sha256=hashlib.sha256(weights).hexdigest())
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertTrue(report.ready_for_backend_validation)
        self.assertEqual(report.model_id, MANIFEST["model_id"])
        self.assertTrue(report.checks["cuda_visible"])
        self.assertTrue(report.checks["weights_checksum_valid"])

    def test_missing_manifest_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertTrue(any("Manifesto" in error for error in report.errors))

    def test_unreviewed_license_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "weights.bin").write_bytes(b"weights")
            manifest = dict(MANIFEST, weights_sha256=hashlib.sha256(b"weights").hexdigest(), license_reviewed=False)
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertFalse(report.checks["license_reviewed"])

    def test_weights_path_cannot_escape_model_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = dict(MANIFEST, weights_file="../outside.bin", weights_sha256=hashlib.sha256(b"weights").hexdigest())
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.checks["weights_present"])


    def test_modified_weights_fail_sha256_integrity_check(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "weights.bin").write_bytes(b"modified-weights")
            manifest = dict(MANIFEST, weights_sha256=hashlib.sha256(b"original-weights").hexdigest())
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertFalse(report.checks["weights_checksum_valid"])
        self.assertTrue(any("SHA-256" in error for error in report.errors))

    def test_missing_cuda_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            weights = b"weights"
            (root / "weights.bin").write_bytes(weights)
            manifest = dict(MANIFEST, weights_sha256=hashlib.sha256(weights).hexdigest())
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (False, "No CUDA"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertFalse(report.checks["cuda_visible"])


if __name__ == "__main__":
    unittest.main()
