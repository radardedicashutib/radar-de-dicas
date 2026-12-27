"""Tests for the private video job orchestration contract."""
import unittest
from uuid import uuid4

from pipeline import ClaimedEvent, JobRecord, VideoJobPipeline, validate_mp4_bytes, InvalidMp4
from result_storage import StoredObject, BUCKET


def fake_mp4():
    return b"\x00\x00\x00\x18ftypisom" + b"\x00" * 40


class Jobs:
    def __init__(self, job):
        self.job = job
        self.completed = None
        self.generating = []
        self.cancelled = []

    def get_job(self, job_id):
        return self.job if self.job and self.job.job_id == job_id else None

    def mark_generating(self, job_id):
        self.generating.append(job_id)

    def mark_completed(self, job_id, storage_key):
        self.completed = (job_id, storage_key)

    def mark_cancelled(self, job_id):
        self.cancelled.append(job_id)


class Generator:
    def __init__(self, scenes=None):
        self.scenes = scenes if scenes is not None else [b"scene"]

    def generate_scenes(self, payload):
        return self.scenes


class Composer:
    def __init__(self, output=None):
        self.output = output if output is not None else fake_mp4()

    def compose(self, scene_videos, payload):
        return self.output


class Validator:
    def __init__(self, error=None):
        self.error = error
        self.calls = []

    def validate(self, content, **kwargs):
        self.calls.append((content, kwargs))
        if self.error:
            raise self.error
        duration = (kwargs.get("min_duration", 12.0) + kwargs.get("max_duration", 12.0)) / 2
        return {"codec": "h264", "width": 576, "height": 1024, "duration_seconds": duration}


class Storage:
    def __init__(self):
        self.objects = {}
        self.upload_args = None

    def upload(self, bucket, key, content, content_type):
        self.upload_args = (bucket, key, content, content_type)
        self.objects[(bucket, key)] = StoredObject(key, content_type, len(content))

    def head(self, bucket, key):
        return self.objects.get((bucket, key))


class Outbox:
    def __init__(self):
        self.acked = []
        self.retried = []

    def acknowledge(self, event_id, worker_id):
        self.acked.append((event_id, worker_id))
        return True

    def retry(self, event_id, worker_id, error):
        self.retried.append((event_id, worker_id, error))
        return "scheduled_retry"


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.owner = str(uuid4())
        self.job_id = str(uuid4())
        self.event = ClaimedEvent(str(uuid4()), self.job_id, "worker-a")
        self.job = JobRecord(self.job_id, self.owner, "queued", {"product": "test", "scenes": [{"duration_seconds": 5}]})
        self.jobs = Jobs(self.job)
        self.storage = Storage()
        self.outbox = Outbox()
        self.validator = Validator()
        self.pipeline = VideoJobPipeline(
            self.jobs, Generator(), Composer(), self.validator, self.storage, self.outbox
        )

    def test_success_validates_before_upload_marks_complete_then_acks(self):
        outcome = self.pipeline.process(self.event)
        expected_key = f"{self.owner}/{self.job_id}/final.mp4"
        self.assertEqual(outcome, "acknowledged")
        self.assertEqual([item[0] for item in self.validator.calls], [b"scene", fake_mp4()])
        self.assertAlmostEqual(self.validator.calls[0][1]["min_duration"], 4.25)
        self.assertAlmostEqual(self.validator.calls[0][1]["max_duration"], 5.75)
        self.assertEqual(self.storage.upload_args[0], BUCKET)
        self.assertEqual(self.storage.upload_args[1], expected_key)
        self.assertEqual(self.jobs.completed, (self.job_id, expected_key))
        self.assertEqual(self.outbox.acked, [(self.event.event_id, "worker-a")])

    def test_media_validation_failure_is_retried_before_upload(self):
        pipeline = VideoJobPipeline(
            self.jobs, Generator(), Composer(),
            Validator(RuntimeError("invalid media")), self.storage, self.outbox
        )
        self.assertEqual(pipeline.process(self.event), "scheduled_retry")
        self.assertIsNone(self.storage.upload_args)
        self.assertIsNone(self.jobs.completed)
        self.assertEqual(self.outbox.retried[0][2], "RuntimeError")

    def test_invalid_mp4_is_retried_and_not_completed(self):
        pipeline = VideoJobPipeline(
            self.jobs, Generator(), Composer(b"not-an-mp4-file"),
            self.validator, self.storage, self.outbox
        )
        self.assertEqual(pipeline.process(self.event), "scheduled_retry")
        self.assertIsNone(self.jobs.completed)
        self.assertEqual(len(self.outbox.retried), 1)
        self.assertEqual(self.outbox.acked, [])

    def test_missing_job_is_retried(self):
        self.jobs.job = None
        self.assertEqual(self.pipeline.process(self.event), "scheduled_retry")
        self.assertEqual(len(self.outbox.retried), 1)

    def test_cancelled_job_is_acked_without_generation(self):
        self.jobs.job = JobRecord(self.job_id, self.owner, "cancelled", {})
        self.assertEqual(self.pipeline.process(self.event), "acknowledged")
        self.assertEqual(self.jobs.generating, [])
        self.assertEqual(self.jobs.cancelled, [])

    def test_empty_scene_output_is_retried(self):
        pipeline = VideoJobPipeline(
            self.jobs, Generator([]), Composer(), self.validator, self.storage, self.outbox
        )
        self.assertEqual(pipeline.process(self.event), "scheduled_retry")
        self.assertIsNone(self.jobs.completed)

    def test_scene_count_must_match_requested_scene_count(self):
        pipeline = VideoJobPipeline(
            self.jobs, Generator([b"scene", b"extra"]), Composer(),
            self.validator, self.storage, self.outbox
        )
        self.assertEqual(pipeline.process(self.event), "scheduled_retry")
        self.assertEqual(self.validator.calls, [])
        self.assertIsNone(self.storage.upload_args)

    def test_invalid_scene_media_is_retried_before_composition(self):
        pipeline = VideoJobPipeline(
            self.jobs, Generator([b"scene"]), Composer(),
            Validator(RuntimeError("invalid scene media")), self.storage, self.outbox
        )
        self.assertEqual(pipeline.process(self.event), "scheduled_retry")
        self.assertIsNone(self.storage.upload_args)
        self.assertIsNone(self.jobs.completed)
        self.assertEqual(self.outbox.retried[0][2], "RuntimeError")

    def test_mp4_signature_validation(self):
        validate_mp4_bytes(fake_mp4())
        with self.assertRaises(InvalidMp4):
            validate_mp4_bytes(b"plain text")

    def test_ack_lease_loss_is_not_reported_as_success(self):
        class LostLeaseOutbox(Outbox):
            def acknowledge(self, event_id, worker_id):
                return False

        pipeline = VideoJobPipeline(
            self.jobs, Generator(), Composer(), self.validator, self.storage, LostLeaseOutbox()
        )
        self.assertEqual(pipeline.process(self.event), "scheduled_retry")
        self.assertIsNotNone(self.jobs.completed)


if __name__ == "__main__":
    unittest.main()
