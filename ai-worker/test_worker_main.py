"""Tests for safe worker startup configuration and preflight gating."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import worker_main


class WorkerMainTests(unittest.TestCase):
    def test_integer_and_boolean_environment_parsing(self):
        with patch.dict(os.environ, {"TEST_NUMBER": "42", "TEST_FLAG": "false"}, clear=False):
            self.assertEqual(worker_main._integer("TEST_NUMBER", 1, 1, 100), 42)
            self.assertFalse(worker_main._boolean("TEST_FLAG", True))

    def test_invalid_environment_values_are_rejected(self):
        with patch.dict(os.environ, {"TEST_NUMBER": "abc"}, clear=False):
            with self.assertRaises(RuntimeError):
                worker_main._integer("TEST_NUMBER", 1, 1, 100)
        with patch.dict(os.environ, {"TEST_FLAG": "maybe"}, clear=False):
            with self.assertRaises(RuntimeError):
                worker_main._boolean("TEST_FLAG", False)

    def test_missing_required_environment_is_rejected(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                worker_main._required("SUPABASE_SERVICE_ROLE_KEY")

    def test_preflight_failure_stops_before_supabase_or_worker_start(self):
        env = {
            "SUPABASE_URL": "https://project.supabase.co",
            "SUPABASE_SERVICE_ROLE_KEY": "test-only-secret",
            "WAN22_REPO_DIR": "/not-used",
            "WAN22_MODEL_DIR": "/not-used",
            "IMAGE_HOST_ALLOWLIST": "images.example",
        }
        report = SimpleNamespace(
            ready_for_backend_validation=False,
            errors=("GPU CUDA não detectada.",),
            warnings=(),
        )
        with patch.dict(os.environ, env, clear=True), \
             patch("worker_main.run_preflight", return_value=report), \
             patch("worker_main.build_wan22_supabase_local_pipeline") as factory:
            self.assertEqual(worker_main.main(), 2)
            factory.assert_not_called()


if __name__ == "__main__":
    unittest.main()
