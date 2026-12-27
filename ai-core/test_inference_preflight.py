import unittest
from inference_preflight import check_inference_preflight
class T(unittest.TestCase):
 def test_blocked_until_all_ready(self):
  self.assertFalse(check_inference_preflight(checkpoint_exists=True,checkpoint_verified=True,model_ready=False,local_runtime_available=True)["ready"])
 def test_ready(self):
  self.assertTrue(check_inference_preflight(checkpoint_exists=True,checkpoint_verified=True,model_ready=True,local_runtime_available=True)["ready"])
if __name__=="__main__": unittest.main()
