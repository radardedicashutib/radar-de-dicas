import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from audio_mix_plan import AudioMixPlan
from audio_muxer import AudioMuxError, mux_audio


def mp4(): return b"\\x00\\x00\\x00\\x18ftypisomdata"


class AudioMuxerTests(unittest.TestCase):
    def test_muxes_narration_and_music_with_local_ffmpeg(self):
        def fake(command,**kwargs):
            Path(command[-1]).write_bytes(mp4())
            return subprocess.CompletedProcess(command,0)
        with patch("audio_muxer.subprocess.run",side_effect=fake) as run:
            result=mux_audio(mp4(),b"voice",b"music",AudioMixPlan("voice.wav","music.wav"),video_duration=12)
        self.assertEqual(result,mp4())
        self.assertIn("amix=inputs=2",run.call_args.args[0][run.call_args.args[0].index("-filter_complex")+1])
    def test_rejects_bad_video_and_missing_music(self):
        with self.assertRaises(ValueError): mux_audio(b"bad",b"voice",None,AudioMixPlan("voice.wav"),video_duration=10)
        with self.assertRaises(ValueError): mux_audio(mp4(),b"voice",None,AudioMixPlan("voice.wav","music.wav"),video_duration=10)
    def test_reports_ffmpeg_failure_safely(self):
        with patch("audio_muxer.subprocess.run",side_effect=FileNotFoundError()):
            with self.assertRaises(AudioMuxError): mux_audio(mp4(),b"voice",None,AudioMixPlan("voice.wav"),video_duration=10)


if __name__ == "__main__": unittest.main()
