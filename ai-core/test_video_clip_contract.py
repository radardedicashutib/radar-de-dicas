import unittest
from video_clip_contract import VideoClipSpec,validate_clip_spec
class T(unittest.TestCase):
 def test_portrait(self): self.assertEqual(validate_clip_spec(VideoClipSpec(16,720,1280,24)).frames,16)
 def test_bad_ratio(self):
  with self.assertRaises(ValueError): validate_clip_spec(VideoClipSpec(16,700,1200,24))
if __name__=="__main__": unittest.main()
