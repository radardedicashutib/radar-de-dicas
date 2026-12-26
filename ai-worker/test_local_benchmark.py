import unittest
from unittest.mock import patch

from local_benchmark import BenchmarkCase, BenchmarkError, run_local_benchmark


class FakeBackend:
    name = "test-local-backend"
    device = "cuda:0"

    def __init__(self, outputs=None):
        self.outputs = list(outputs or [b"\x00\x00\x00\x18ftypisom-video"])
        self.calls = []

    def generate_video(self, **kwargs):
        self.calls.append(kwargs)
        return self.outputs.pop(0)


class LocalBenchmarkTests(unittest.TestCase):
    def case(self, name="product-demo"):
        return BenchmarkCase(name, "Realistic product demonstration", b"reference", 5)

    def test_runs_local_cases_and_reports_metrics(self):
        backend = FakeBackend([b"\x00\x00\x00\x18ftypisom-video", b"\x00\x00\x00\x18ftypisom-second"])
        cases = [self.case("a"), self.case("b")]
        with patch("local_benchmark.time.perf_counter", side_effect=[0, 2, 3, 7]):
            report = run_local_benchmark(backend, cases, seed=7)
        self.assertEqual(report.backend_name, "test-local-backend")
        self.assertEqual(report.device, "cuda:0")
        self.assertEqual(len(report.samples), 2)
        self.assertEqual(report.average_seconds, 3.0)
        self.assertEqual(report.total_output_bytes, len(b"\x00\x00\x00\x18ftypisom-video") + len(b"\x00\x00\x00\x18ftypisom-second"))
        self.assertEqual(backend.calls[0]["seed"], 7)
        self.assertEqual(backend.calls[0]["height"], 1024)

    def test_rejects_empty_cases(self):
        with self.assertRaises(ValueError):
            run_local_benchmark(FakeBackend(), [])

    def test_rejects_non_portrait_resolution(self):
        invalid = BenchmarkCase("wide", "Prompt", b"ref", 5, width=1024, height=576)
        with self.assertRaises(ValueError):
            run_local_benchmark(FakeBackend(), [invalid])

    def test_rejects_empty_output(self):
        with self.assertRaises(BenchmarkError):
            run_local_benchmark(FakeBackend([b""]), [self.case()])

    def test_rejects_non_mp4_output(self):
        with self.assertRaises(BenchmarkError):
            run_local_benchmark(FakeBackend([b"not-a-real-mp4"]), [self.case()])

    def test_reports_backend_failure_without_leaking_exception_text(self):
        class BrokenBackend(FakeBackend):
            def generate_video(self, **kwargs):
                raise RuntimeError("secret prompt or key")

        with self.assertRaises(BenchmarkError) as raised:
            run_local_benchmark(BrokenBackend(), [self.case()])
        self.assertNotIn("secret prompt", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
