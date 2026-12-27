import unittest
from audio_mix_plan import AudioMixPlan, validate_audio_plan


class AudioMixPlanTests(unittest.TestCase):
    def test_validates_narration_and_music_mix(self):
        report=validate_audio_plan(AudioMixPlan("voice.wav","music.wav"),video_duration=20)
        self.assertTrue(report["has_music"])
    def test_rejects_missing_narration_and_invalid_gain(self):
        with self.assertRaises(ValueError): validate_audio_plan(AudioMixPlan(" "),video_duration=10)
        with self.assertRaises(ValueError): validate_audio_plan(AudioMixPlan("voice.wav",narration_gain_db=20),video_duration=10)


if __name__ == "__main__": unittest.main()
