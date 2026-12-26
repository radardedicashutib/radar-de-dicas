"""Tests for Supabase job/outbox adapters with mocked HTTP."""
import json
import unittest
from unittest.mock import patch
from uuid import uuid4

from supabase_repository import (
    SupabaseDatabaseError,
    SupabaseJobRepository,
    SupabaseOutboxController,
)


class FakeResponse:
    def __init__(self, body=b""):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.body


def response(value):
    return FakeResponse(json.dumps(value).encode("utf-8"))


class SupabaseRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.repo = SupabaseJobRepository("https://project.supabase.co", "private-test-key")
        self.owner = str(uuid4())
        self.job_id = str(uuid4())

    def test_get_job_maps_database_row(self):
        row = [{
            "id": self.job_id,
            "user_id": self.owner,
            "status": "queued",
            "input_payload": {"product": {"name": "Demo"}},
        }]
        with patch("supabase_repository.urlopen", return_value=response(row)):
            job = self.repo.get_job(self.job_id)
        self.assertEqual(job.job_id, self.job_id)
        self.assertEqual(job.owner_id, self.owner)
        self.assertEqual(job.payload["product"]["name"], "Demo")

    def test_get_job_returns_none_when_missing(self):
        with patch("supabase_repository.urlopen", return_value=response([])):
            self.assertIsNone(self.repo.get_job(self.job_id))

    def test_mark_generating_is_conditional_patch(self):
        with patch("supabase_repository.urlopen", return_value=response([{"id": self.job_id}])) as mocked:
            self.repo.mark_generating(self.job_id)
        request = mocked.call_args.args[0]
        self.assertEqual(request.method, "PATCH")
        self.assertIn("status=in.", request.full_url)
        self.assertIn("generating", request.data.decode())

    def test_outbox_claim_maps_events(self):
        event_id = str(uuid4())
        rows = [{"id": event_id, "job_id": self.job_id}]
        with patch("supabase_repository.urlopen", return_value=response(rows)):
            events = SupabaseOutboxController(
                "https://project.supabase.co", "private-test-key"
            ).claim("worker-1")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_id, event_id)
        self.assertEqual(events[0].worker_id, "worker-1")

    def test_acknowledgement_requires_true(self):
        with patch("supabase_repository.urlopen", return_value=response(True)):
            self.assertTrue(SupabaseOutboxController(
                "https://project.supabase.co", "private-test-key"
            ).acknowledge(str(uuid4()), "worker-1"))

    def test_lease_renewal_requires_true(self):
        with patch("supabase_repository.urlopen", return_value=response(True)):
            result = SupabaseOutboxController(
                "https://project.supabase.co", "private-test-key"
            ).renew(str(uuid4()), "worker-1")
        self.assertTrue(result)

    def test_retry_returns_known_outcome(self):
        with patch("supabase_repository.urlopen", return_value=response("scheduled_retry")):
            result = SupabaseOutboxController(
                "https://project.supabase.co", "private-test-key"
            ).retry(str(uuid4()), "worker-1", "TimeoutError")
        self.assertEqual(result, "scheduled_retry")

    def test_rejects_invalid_job_id(self):
        with self.assertRaises(ValueError):
            self.repo.get_job("not-a-uuid")

    def test_rejects_non_https_project(self):
        with self.assertRaises(ValueError):
            SupabaseJobRepository("http://project.supabase.co", "secret")


if __name__ == "__main__":
    unittest.main()
