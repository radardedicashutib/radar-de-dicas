import unittest
from finalization_bundle import FinalizationError, finalize_render
from audio_mix_plan import AudioMixPlan

MP4 = b"\x00\x00\x00\x18ftypisomdata"

class FinalizationBundleTests(unittest.TestCase):
    def metadata(self, audio=0):
        return {"codec":"h264","width":576,"height":1024,"duration_seconds":12.0,
                "audio_streams":audio,"size_bytes":len(MP4)}

    def test_builds_video_only_verified_package(self):
        video, report = finalize_render(MP4, job_id="job-1", product_name="Produto",
            scene_ids=["s1"], expected_duration=12, probe_metadata=self.metadata())
        self.assertEqual(video, MP4)
        self.assertEqual(report["qa"]["format"], "mp4")
        self.assertEqual(report["manifest"]["job_id"], "job-1")

    def test_requires_real_probe_metadata_and_narration(self):
        with self.assertRaises(FinalizationError):
            finalize_render(MP4, job_id="job", product_name="P", scene_ids=["s1"],
                            expected_duration=12)
        with self.assertRaises(FinalizationError):
            finalize_render(MP4, job_id="job", product_name="P", scene_ids=["s1"],
                expected_duration=12, audio_plan=AudioMixPlan("voice.wav"),
                probe_metadata=self.metadata(1))

if __name__ == "__main__": unittest.main()
