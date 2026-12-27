import unittest
import latent_denoiser as m
class T(unittest.TestCase):
 def test_optional_dependency(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_latent_denoiser()
  else:
   model=m.build_latent_denoiser(8,16); x=m.torch.rand(1,8,2,4,4); self.assertEqual(tuple(model(x).shape),tuple(x.shape))
