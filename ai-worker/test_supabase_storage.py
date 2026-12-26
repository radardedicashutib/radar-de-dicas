"""Unit tests for the Supabase private storage adapter (network mocked)."""
import json
import unittest
from unittest.mock import patch

from supabase_storage import SupabasePrivateVideoStorage, SupabaseStorageError
from result_storage import BUCKET


class FakeResponse:
    def __init__(self, status=200, headers=None, body=b""):
        self.status = status
        self.headers = headers or {}
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, amount=-1):
        return self.body if amount < 0 else self.body[:amount]


class SupabaseStorageTests(unittest.TestCase):
    def setUp(self):
        self.storage = SupabasePrivateVideoStorage(
            "https://project.supabase.co", "service-role-test-key"
        )

    def test_rejects_non_https_project(self):
        with self.assertRaises(ValueError):
            SupabasePrivateVideoStorage("http://project.supabase.co", "secret")

    def test_upload_uses_private_storage_endpoint_and_mp4_type(self):
        with patch("supabase_storage.urlopen", return_value=FakeResponse()) as open_mock:
            self.storage.upload(BUCKET, "owner/job/final.mp4", b"mp4", "video/mp4")
        request = open_mock.call_args.args[0]
        self.assertEqual(request.method, "POST")
        self.assertIn("/object/ai-video-results/owner/job/final.mp4", request.full_url)
        self.assertEqual(request.get_header("Content-type"), "video/mp4")
        self.assertEqual(request.data, b"mp4")
        self.assertEqual(request.get_header("X-upsert"), "true")

    def test_head_returns_object_metadata(self):
        response = FakeResponse(
            headers={"Content-Type": "video/mp4", "Content-Length": "1234"}
        )
        with patch("supabase_storage.urlopen", return_value=response):
            obj = self.storage.head(BUCKET, "owner/job/final.mp4")
        self.assertEqual(obj.content_type, "video/mp4")
        self.assertEqual(obj.size_bytes, 1234)

    def test_signed_url_is_project_scoped(self):
        body = json.dumps({"signedURL": "/storage/v1/object/sign/ai-video-results/a/b.mp4?token=x"}).encode()
        with patch("supabase_storage.urlopen", return_value=FakeResponse(body=body)):
            url = self.storage.create_signed_url(BUCKET, "a/b.mp4", 600)
        self.assertTrue(url.startswith("https://project.supabase.co/"))
        self.assertIn("token=x", url)

    def test_rejects_external_signed_url(self):
        body = json.dumps({"signedURL": "https://attacker.example/steal"}).encode()
        with patch("supabase_storage.urlopen", return_value=FakeResponse(body=body)):
            with self.assertRaises(SupabaseStorageError):
                self.storage.create_signed_url(BUCKET, "a/b.mp4", 600)

    def test_rejects_invalid_object_path(self):
        with self.assertRaises(ValueError):
            self.storage.upload(BUCKET, "../escape/final.mp4", b"mp4", "video/mp4")

    def test_rejects_wrong_content_type(self):
        with self.assertRaises(ValueError):
            self.storage.upload(BUCKET, "a/b.mp4", b"image", "image/png")


if __name__ == "__main__":
    unittest.main()
