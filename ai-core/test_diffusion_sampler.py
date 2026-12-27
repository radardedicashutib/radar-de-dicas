import unittest
from diffusion_sampler import sample_latents
from diffusion_schedule import linear_beta_schedule
class T(unittest.TestCase):
 def test_sampling(self):
  s=linear_beta_schedule(5); out=sample_latents([0.2,0.4],[4,2,0],lambda x,t:[0.0]*len(x),s); self.assertEqual(len(out),2)
 def test_empty(self):
  with self.assertRaises(ValueError): sample_latents([1],[],lambda x,t:x,linear_beta_schedule(3))
