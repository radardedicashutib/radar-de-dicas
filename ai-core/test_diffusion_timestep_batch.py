import unittest
from diffusion_timestep_batch import validate_timestep_batch
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_timestep_batch([0,2],2,3),[0,2])
 def test_bad(self):
  with self.assertRaises(ValueError): validate_timestep_batch([3],1,3)
if __name__=="__main__": unittest.main()
