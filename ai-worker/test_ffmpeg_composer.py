import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from ffmpeg_composer import CompositionError, FFmpegSceneComposer


def mp4(payload=b"scene"):
    return b"\\x00\\x00\\x00\\x18ftypisom" + payload


class FFmpegComposerTests(unittest.TestCase):
    def test_composes_scenes_with_two_ffmpeg_passes_per_scene(self):
        calls = []

        def fake_run(command, **kwargs):
            calls.append(command)
            output = Path(command[-1])
            output.write_bytes(mp4(b"composed"))
            return subprocess.CompletedProcess(command, 0, b"", b"")

        composer = FFmpegSceneComposer()
        with patch("ffmpeg_composer.subprocess.run", side_effect=fake_run):
            result = composer.compose([mp4(b"a"), mp4(b"b")], {})
        self.assertEqual(result, mp4(b"composed"))
        self.assertEqual(len(calls), 3)
        self.assertIn("576:1024", calls[0][calls[0].index("-vf") + 1])

    def test_rejects_non_mp4_scene(self):
        with self.assertRaises(ValueError):
            FFmpegSceneComposer().compose([b"not-an-mp4-file"], {})

    def test_rejects_too_many_scenes(self):
        with self.assertRaises(ValueError):
            FFmpegSceneComposer().compose([mp4()] * 9, {})

    def test_ffmpeg_missing_is_reported(self):
        with patch(
            "ffmpeg_composer.subprocess.run",
            side_effect=FileNotFoundError(),
        ):
            with self.assertRaises(CompositionError):
                FFmpegSceneComposer().compose([mp4()], {})

    def test_ffmpeg_failure_does_not_expose_stderr(self):
        def failed(command, **kwargs):
            return subprocess.CompletedProcess(command, 2, b"", b"private input path")

        with patch("ffmpeg_composer.subprocess.run", side_effect=failed):
            with self.assertRaises(CompositionError) as raised:
                FFmpegSceneComposer().compose([mp4()], {})
        self.assertNotIn("private input path", str(raised.exception))

    def test_rejects_output_above_limit(self):
        def too_large(command, **kwargs):
            Path(command[-1]).write_bytes(mp4(b"x" * 2048))
            return subprocess.CompletedProcess(command, 0, b"", b"")

        composer = FFmpegSceneComposer(max_output_bytes=1024)
        with patch("ffmpeg_composer.subprocess.run", side_effect=too_large):
            with self.assertRaises(CompositionError):
                composer.compose([mp4()], {})


if __name__ == "__main__":
    unittest.main()
