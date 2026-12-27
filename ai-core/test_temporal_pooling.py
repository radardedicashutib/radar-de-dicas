import unittest
from temporal_pooling import temporal_mean_pool
class T(unittest.TestCase):
 def test_pool(self): self.assertEqual(temporal_mean_pool([[1,3],[3,5],[5,7],[7,9]],2),[[2,4],[6,8]])
 def test_bad(self):
  with self.assertRaises(ValueError): temporal_mean_pool([[1]],2)
if __name__=="__main__": unittest.main()
