import unittest
from inference_config import InferenceConfig
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(InferenceConfig().validate().steps,30)
 def test_bad(self):
  with self.assertRaises(ValueError): InferenceConfig(0,1,0).validate()
if __name__=="__main__": unittest.main()
