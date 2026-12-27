import unittest
from video_runtime_preflight import runtime_preflight
class T(unittest.TestCase):
 def test_reports_shape(self):
  r=runtime_preflight(); self.assertIn("ready",r); self.assertIn("missing",r); self.assertTrue(r["trained_checkpoint_required"])
if __name__=="__main__": unittest.main()
