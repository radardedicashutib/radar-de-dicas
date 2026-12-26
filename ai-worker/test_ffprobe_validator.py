import json
import subprocess
import unittest
from unittest.mock import patch

from ffprobe_validator import FFprobeValidator, MediaValidationError


def mp4():
    return b"\x00\x00\x00\x18ftypisom" + b"fake"


def metadata(width=576, height=1024, codec="h264", duration="12.5", streams=None):
    return {
        "streams": streams if streams is not None else [{
            "codec_type": "video", "codec_name": codec, "width": width,
            "height": height, "avg_frame_rate": "30/1",
        }],
        "format": {"duration": duration},
    }


class FFprobeValidatorTests(unittest.TestCase):
    def test_accepts_vertical_h264_mp4(self):
        output = json.dumps(metadata()).encode()
        with patch("ffprobe_validator.subprocess.run", return_value=subprocess.CompletedProcess([], 0, output, b"")):
            result = FFprobeValidator().validate(mp4())
        self.assertEqual(result["width"], 576)
        self.assertEqual(result["height"], 1024)
        self.assertEqual(result["duration_seconds"], 12.5)

    def test_rejects_bad_signature(self):
        with self.assertRaises(MediaValidationError):
            FFprobeValidator().validate(b"not an mp4 file")

    def test_rejects_non_h264(self):
        output = json.dumps(metadata(codec="hevc")).encode()
        with patch("ffprobe_validator.subprocess.run", return_value=subprocess.CompletedProcess([], 0, output, b"")):
            with self.assertRaises(MediaValidationError):
                FFprobeValidator().validate(mp4())

    def test_rejects_wrong_dimensions(self):
        output = json.dumps(metadata(width=1920, height=1080)).encode()
        with patch("ffprobe_validator.subprocess.run", return_value=subprocess.CompletedProcess([], 0, output, b"")):
            with self.assertRaises(MediaValidationError):
                FFprobeValidator().validate(mp4())

    def test_rejects_missing_video_stream(self):
        output = json.dumps(metadata(streams=[])).encode()
        with patch("ffprobe_validator.subprocess.run", return_value=subprocess.CompletedProcess([], 0, output, b"")):
            with self.assertRaises(MediaValidationError):
                FFprobeValidator().validate(mp4())

    def test_rejects_invalid_probe_output(self):
        with patch("ffprobe_validator.subprocess.run", return_value=subprocess.CompletedProcess([], 0, b"{}", b"")):
            with self.assertRaises(MediaValidationError):
                FFprobeValidator().validate(mp4())

    def test_reports_missing_ffprobe(self):
        with patch("ffprobe_validator.subprocess.run", side_effect=FileNotFoundError()):
            with self.assertRaises(MediaValidationError):
                FFprobeValidator().validate(mp4())

    def test_rejects_probe_failure(self):
        with patch("ffprobe_validator.subprocess.run", return_value=subprocess.CompletedProcess([], 1, b"", b"")):
            with self.assertRaises(MediaValidationError):
                FFprobeValidator().validate(mp4())


if __name__ == "__main__":
    unittest.main()
