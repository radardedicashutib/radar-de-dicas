import unittest
from unittest.mock import patch

import doctor


class WorkerDoctorTests(unittest.TestCase):
    def test_host_resource_diagnostics_are_nonnegative_or_unknown(self):
        memory = doctor._memory_status()
        disk = doctor._disk_status()
        for value in memory.values():
            self.assertTrue(value is None or value >= 0)
        for value in disk.values():
            self.assertTrue(value is None or value >= 0)

    def test_integer_parser_rejects_invalid_memory_values(self):
        self.assertEqual(doctor._integer("24576"), 24576)
        self.assertIsNone(doctor._integer("N/A"))

    @patch("doctor._nvidia_status", return_value={"available": False, "reason": "not found"})
    @patch("doctor._version", return_value=None)
    def test_report_never_claims_model_or_generation_ready(self, _version, _nvidia):
        report = doctor.collect_diagnostics()
        self.assertFalse(report["model_installed"])
        self.assertFalse(report["generative_video_ready"])
        self.assertFalse(report["ffmpeg"]["available"])
        self.assertFalse(report["ffprobe"]["available"])
        self.assertIn("pytorch", report)
        self.assertIn("cpu_count", report)
        self.assertIn("memory", report)
        self.assertIn("total_mb", report["memory"])
        self.assertIn("disk_at_working_directory", report)
        self.assertIn("free_gb", report["disk_at_working_directory"])


if __name__ == "__main__":
    unittest.main()
