import unittest

from job_queue import (
    JobNotFound,
    JobQueue,
    JobStatus,
    QueueLimitReached,
    InvalidJobTransition,
)


class JobQueueTests(unittest.TestCase):
    def setUp(self):
        self.queue = JobQueue(max_active_per_owner=1)

    def test_submit_and_read_by_owner(self):
        job = self.queue.submit("user-a", {"format": "9:16"})
        self.assertEqual(job.status, JobStatus.QUEUED)
        self.assertEqual(self.queue.get_for_owner(job.job_id, "user-a").job_id, job.job_id)

    def test_owner_cannot_read_another_users_job(self):
        job = self.queue.submit("user-a", {})
        with self.assertRaises(JobNotFound):
            self.queue.get_for_owner(job.job_id, "user-b")

    def test_active_limit_is_enforced_per_owner(self):
        self.queue.submit("user-a", {})
        with self.assertRaises(QueueLimitReached):
            self.queue.submit("user-a", {})
        self.queue.submit("user-b", {})

    def test_cancel_is_terminal(self):
        job = self.queue.submit("user-a", {})
        cancelled = self.queue.cancel(job.job_id, "user-a")
        self.assertEqual(cancelled.status, JobStatus.CANCELLED)
        with self.assertRaises(InvalidJobTransition):
            self.queue.update_status(job.job_id, JobStatus.GENERATING, 10, "Gerando")

    def test_completed_requires_full_progress(self):
        job = self.queue.submit("user-a", {})
        with self.assertRaises(InvalidJobTransition):
            self.queue.update_status(job.job_id, JobStatus.COMPLETED, 99, "Pronto")

    def test_invalid_progress_is_rejected(self):
        job = self.queue.submit("user-a", {})
        with self.assertRaises(ValueError):
            self.queue.update_status(job.job_id, JobStatus.GENERATING, 101, "Gerando")


if __name__ == "__main__":
    unittest.main()
