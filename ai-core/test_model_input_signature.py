import unittest
from model_input_signature import input_signature
class T(unittest.TestCase):
 def test_stable(self): self.assertEqual(input_signature(clip_shape=[1,3,8,64,64],token_length=32)["sha256"],input_signature(clip_shape=[1,3,8,64,64],token_length=32)["sha256"])
 def test_bad(self):
  with self.assertRaises(ValueError): input_signature(clip_shape=[1,3],token_length=4)
if __name__=="__main__": unittest.main()
