import unittest
from temporal_valid_mask import build_temporal_mask
class T(unittest.TestCase):
 def test_mask(self): self.assertEqual(build_temporal_mask([2,3],3),[[True,True,False],[True,True,True]])
 def test_bad(self):
  with self.assertRaises(ValueError): build_temporal_mask([4],3)
if __name__=="__main__": unittest.main()
