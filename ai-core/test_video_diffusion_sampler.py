import unittest
import video_diffusion_sampler as m
class TestSampler(unittest.TestCase):
 def test_dependency_guard(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.sample_video_latent(None,None,(1,1,2,2,2),None)
 def test_invalid_shape_when_torch_available(self):
  if m.torch is not None:
   with self.assertRaises(ValueError): m.sample_video_latent(None,m.torch.zeros(1,2),(1,1,2),m.torch.ones(4))
if __name__=="__main__": unittest.main()
