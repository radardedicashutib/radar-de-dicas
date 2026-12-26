import unittest
from unittest.mock import patch

import doctor


class WorkerDoctorTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
