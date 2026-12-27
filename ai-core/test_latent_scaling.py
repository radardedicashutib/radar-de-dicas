import unittest
from latent_scaling import scale_latents,unscale_latents
class T(unittest.TestCase):
 def test_roundtrip(self): self.assertEqual(unscale_latents(scale_latents([1,2],.5),.5),[1,2])
 def test_bad_factor(self):
  with self.assertRaises(ValueError): scale_latents([1],0)
if __name__=="__main__": unittest.main()
