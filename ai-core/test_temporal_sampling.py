import unittest
from temporal_sampling import sample_frame_indices
class T(unittest.TestCase):
 def test_uniform(self): self.assertEqual(sample_frame_indices(9,3),[0,4,8])
 def test_too_many(self):
  with self.assertRaises(ValueError): sample_frame_indices(2,3)
if __name__=="__main__": unittest.main()
