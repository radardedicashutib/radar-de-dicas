"""Unit tests for the outbox polling runner."""
import unittest
from threading import Event

from pipeline import ClaimedEvent
from runner import WorkerRunner


class FakeOutbox:
    def __init__(self, batches):
        self.batches = list(batches)
        self.calls = []

    def claim(self, worker_id, batch_size=1, lease_seconds=300):
        self.calls.append((worker_id, batch_size, lease_seconds))
        return self.batches.pop(0) if self.batches else []


class FakePipeline:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.events = []

    def process(self, event):
        self.events.append(event)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class WorkerRunnerTests(unittest.TestCase):
    def event(self, number):
        return ClaimedEvent(f"event-{number}", f"job-{number}", "worker-a")

    def test_run_once_processes_batch_and_counts_outcomes(self):
        events = [self.event(1), self.event(2), self.event(3)]
        outbox = FakeOutbox([events])
        pipeline = FakePipeline(["acknowledged", "scheduled_retry", "unknown"])
        runner = WorkerRunner(outbox, pipeline, "worker-a", batch_size=3)

        result = runner.run_once()

        self.assertEqual(result, {
            "claimed": 3, "acknowledged": 1, "retried": 1, "other": 1
        })
        self.assertEqual(pipeline.events, events)
        self.assertEqual(outbox.calls, [("worker-a", 3, 300)])

    def test_pipeline_exception_does_not_stop_remaining_batch(self):
        events = [self.event(1), self.event(2)]
        pipeline = FakePipeline([RuntimeError("private detail"), "acknowledged"])
        runner = WorkerRunner(FakeOutbox([events]), pipeline, "worker-a")

        result = runner.run_once()

        self.assertEqual(result["other"], 1)
        self.assertEqual(result["acknowledged"], 1)

    def test_empty_batch_returns_zero_claimed(self):
        runner = WorkerRunner(FakeOutbox([[]]), FakePipeline([]), "worker-a")
        self.assertEqual(runner.run_once()["claimed"], 0)

    def test_invalid_configuration_is_rejected(self):
        with self.assertRaises(ValueError):
            WorkerRunner(FakeOutbox([]), FakePipeline([]), "", poll_interval=1)

    def test_run_forever_waits_and_stops_when_event_is_set(self):
        stop = Event()
        waits = []

        class StoppingEvent:
            def is_set(self):
                return False

            def wait(self, delay):
                waits.append(delay)
                stop.set()
                return True

        runner = WorkerRunner(
            FakeOutbox([[]]), FakePipeline([]), "worker-a", poll_interval=0.5
        )
        runner.run_forever(StoppingEvent())
        self.assertEqual(waits, [0.5])


if __name__ == "__main__":
    unittest.main()
