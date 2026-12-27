import unittest
from conditioning_dropout_mask import build_dropout_mask
class T(unittest.TestCase):
 def test_mask(self): self.assertEqual(build_dropout_mask([.1,.9],.5),[True,False])
 def test_bad(self):
  with self.assertRaises(ValueError): build_dropout_mask([],0.5)
if __name__=="__main__": unittest.main()
