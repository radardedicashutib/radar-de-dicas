"""Tests for private generated-video result validation and delivery."""
import unittest
from uuid import uuid4

from result_storage import (
    BUCKET,
    MAX_RESULT_BYTES,
    SIGNED_URL_TTL_SECONDS,
    StoredObject,
    issue_result_download,
    result_key,
)


class FakeStorage:
    def __init__(self, obj):
        self.obj = obj
        self.signed_args = None

    def head(self, bucket, key):
        return self.obj

    def create_signed_url(self, bucket, key, expires_in):
        self.signed_args = (bucket, key, expires_in)
        return "https://storage.example.test/signed/final.mp4?token=temporary"


class ResultStorageTests(unittest.TestCase):
    def setUp(self):
        self.owner = str(uuid4())
        self.job = str(uuid4())
        self.key = result_key(self.owner, self.job)

    def test_builds_scoped_key(self):
        self.assertEqual(self.key, f"{self.owner}/{self.job}/final.mp4")

    def test_rejects_invalid_ids(self):
        with self.assertRaises(ValueError):
            result_key("../other-user", self.job)

    def test_issues_short_lived_url_for_owned_mp4(self):
        storage = FakeStorage(StoredObject(self.key, "video/mp4", 1024))
        url = issue_result_download(
            storage,
            authenticated_user_id=self.owner,
            job_owner_id=self.owner,
            job_id=self.job,
        )
        self.assertTrue(url.startswith("https://"))
        self.assertEqual(storage.signed_args, (BUCKET, self.key, SIGNED_URL_TTL_SECONDS))

    def test_denies_other_user_before_signing(self):
        storage = FakeStorage(StoredObject(self.key, "video/mp4", 1024))
        with self.assertRaises(PermissionError):
            issue_result_download(
                storage,
                authenticated_user_id=str(uuid4()),
                job_owner_id=self.owner,
                job_id=self.job,
            )
        self.assertIsNone(storage.signed_args)

    def test_rejects_wrong_mime(self):
        storage = FakeStorage(StoredObject(self.key, "image/png", 1024))
        with self.assertRaises(ValueError):
            issue_result_download(
                storage,
                authenticated_user_id=self.owner,
                job_owner_id=self.owner,
                job_id=self.job,
            )
        self.assertIsNone(storage.signed_args)

    def test_rejects_oversized_file(self):
        storage = FakeStorage(StoredObject(self.key, "video/mp4", MAX_RESULT_BYTES + 1))
        with self.assertRaises(ValueError):
            issue_result_download(
                storage,
                authenticated_user_id=self.owner,
                job_owner_id=self.owner,
                job_id=self.job,
            )

    def test_rejects_wrong_object_key(self):
        storage = FakeStorage(StoredObject("someone-else/final.mp4", "video/mp4", 1024))
        with self.assertRaises(ValueError):
            issue_result_download(
                storage,
                authenticated_user_id=self.owner,
                job_owner_id=self.owner,
                job_id=self.job,
            )


if __name__ == "__main__":
    unittest.main()
