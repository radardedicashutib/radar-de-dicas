import unittest
from video_frame_export import export_clip_frames
class T(unittest.TestCase):
 def test_rejects_bad_shape(self):
  with self.assertRaises(ValueError): export_clip_frames(None,"/tmp/frames")
if __name__=="__main__": unittest.main()
