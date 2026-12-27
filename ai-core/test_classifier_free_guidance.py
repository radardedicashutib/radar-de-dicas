import unittest
from classifier_free_guidance import apply_guidance
class T(unittest.TestCase):
 def test_guidance(self): self.assertEqual(apply_guidance([1,2],[3,4],2),[5,6])
 def test_mismatch(self):
  with self.assertRaises(ValueError): apply_guidance([1],[1,2],1)
if __name__=="__main__": unittest.main()
