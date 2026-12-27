import unittest
from inference_result import InferenceResult, validate_inference_result
MP4=b"\x00\x00\x00\x18ftypisomdata"

class InferenceResultTests(unittest.TestCase):
    def result(self, **kw):
        data=dict(request_id="r1",video_bytes=MP4,seed=7,width=576,height=1024,
                  duration_seconds=5,model_revision="rev1")
        data.update(kw); return InferenceResult(**data)
    def test_accepts_matching_mp4(self):
        self.assertTrue(validate_inference_result(self.result(),expected_request_id="r1",expected_seed=7)["valid"])
    def test_rejects_mismatch_or_invalid_video(self):
        with self.assertRaises(ValueError): validate_inference_result(self.result(seed=8),expected_request_id="r1",expected_seed=7)
        with self.assertRaises(ValueError): validate_inference_result(self.result(video_bytes=b"bad"),expected_request_id="r1",expected_seed=7)
    def test_rejects_wrong_dimensions(self):
        with self.assertRaises(ValueError): validate_inference_result(self.result(width=1920),expected_request_id="r1",expected_seed=7)
if __name__ == "__main__": unittest.main()
