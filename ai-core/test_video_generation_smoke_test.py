import unittest
from video_generation_smoke_test import build_smoke_test_report
class T(unittest.TestCase):
 def test_all_gates_required(self):
  r=build_smoke_test_report(runtime_ready=True,checkpoint_verified=True,conditioning_ready=True,decoder_ready=True,mp4_verified=False)
  self.assertFalse(r["passed"]); self.assertFalse(r["can_enable_product"])
if __name__=="__main__": unittest.main()
