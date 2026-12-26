import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from runtime_preflight import run_preflight


MANIFEST = {
    "model_id": "project-local-video-model",
    "model_version": "0.1",
    "weights_files": [],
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
            manifest = dict(MANIFEST, weights_files=[{"path": "weights.bin", "sha256": hashlib.sha256(weights).hexdigest()}])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertTrue(report.ready_for_backend_validation)
        self.assertEqual(report.model_id, MANIFEST["model_id"])
        self.assertTrue(report.checks["cuda_visible"])
        self.assertTrue(report.checks["weights_checksum_valid"])

    def test_empty_model_id_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            weights = b"weights"
            (root / "weights.bin").write_bytes(weights)
            manifest = dict(MANIFEST, model_id=" ", weights_files=[{"path": "weights.bin", "sha256": hashlib.sha256(weights).hexdigest()}])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertIsNone(report.model_id)
        self.assertTrue(any("model_id" in error for error in report.errors))

    def test_empty_model_version_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            weights = b"weights"
            (root / "weights.bin").write_bytes(weights)
            manifest = dict(MANIFEST, model_version="", weights_files=[{"path": "weights.bin", "sha256": hashlib.sha256(weights).hexdigest()}])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertTrue(any("model_version" in error for error in report.errors))

    def test_missing_manifest_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertTrue(any("Manifesto" in error for error in report.errors))

    def test_unreviewed_license_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "weights.bin").write_bytes(b"weights")
            manifest = dict(MANIFEST, weights_files=[{"path": "weights.bin", "sha256": hashlib.sha256(b"weights").hexdigest()}], license_reviewed=False)
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertFalse(report.checks["license_reviewed"])

    def test_weights_path_cannot_escape_model_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = dict(MANIFEST, weights_files=[{"path": "../outside.bin", "sha256": hashlib.sha256(b"weights").hexdigest()}])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.checks["weights_present"])


    def test_modified_weights_fail_sha256_integrity_check(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "weights.bin").write_bytes(b"modified-weights")
            manifest = dict(MANIFEST, weights_files=[{"path": "weights.bin", "sha256": hashlib.sha256(b"original-weights").hexdigest()}])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertFalse(report.checks["weights_checksum_valid"])
        self.assertTrue(any("SHA-256" in error for error in report.errors))

    def test_multiple_weight_shards_are_all_verified(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shard_a, shard_b = b"shard-a", b"shard-b"
            (root / "a.safetensors").write_bytes(shard_a)
            (root / "b.safetensors").write_bytes(shard_b)
            manifest = dict(MANIFEST, weights_files=[
                {"path": "a.safetensors", "sha256": hashlib.sha256(shard_a).hexdigest()},
                {"path": "b.safetensors", "sha256": hashlib.sha256(shard_b).hexdigest()},
            ])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertTrue(report.ready_for_backend_validation)
        self.assertEqual(report.checks["weights_file_count"], 2)

    def test_duplicate_weight_entries_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            weights = b"shard"
            (root / "weights.bin").write_bytes(weights)
            entry = {"path": "weights.bin", "sha256": hashlib.sha256(weights).hexdigest()}
            manifest = dict(MANIFEST, weights_files=[entry, entry])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (True, "Test GPU"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertFalse(report.checks["weights_present"])

    def test_missing_cuda_blocks_readiness(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            weights = b"weights"
            (root / "weights.bin").write_bytes(weights)
            manifest = dict(MANIFEST, weights_files=[{"path": "weights.bin", "sha256": hashlib.sha256(weights).hexdigest()}])
            (root / "model-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            report = run_preflight(directory, cuda_probe=lambda: (False, "No CUDA"))
        self.assertFalse(report.ready_for_backend_validation)
        self.assertFalse(report.checks["cuda_visible"])


if __name__ == "__main__":
    unittest.main()
