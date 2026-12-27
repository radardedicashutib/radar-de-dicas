import unittest
from conditioning_fusion import fuse_condition_vectors
class T(unittest.TestCase):
 def test_average(self): self.assertEqual(fuse_condition_vectors([1,3],[3,1])["fused"],[2,2])
 def test_mismatch(self):
  with self.assertRaises(ValueError): fuse_condition_vectors([1],[1,2])
if __name__=="__main__": unittest.main()
