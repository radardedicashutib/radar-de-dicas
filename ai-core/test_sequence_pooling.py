import unittest
from sequence_pooling import masked_mean_pool
class T(unittest.TestCase):
 def test_masked(self): self.assertEqual(masked_mean_pool([[1,3],[3,5]],[True,False]),[1,3])
 def test_empty_mask(self):
  with self.assertRaises(ValueError): masked_mean_pool([[1]],[False])
if __name__=="__main__": unittest.main()
