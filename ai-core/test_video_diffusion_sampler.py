import unittest
import video_diffusion_sampler as m
class TestSampler(unittest.TestCase):
 def test_dependency_guard(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.sample_video_latent(None,None,(1,1,2,2,2),None)
 def test_invalid_shape_when_torch_available(self):
  if m.torch is not None:
   with self.assertRaises(ValueError): m.sample_video_latent(None,m.torch.zeros(1,2),(1,1,2),m.torch.ones(4))
 def test_rejects_non_finite_condition(self):
  if m.torch is not None:
   with self.assertRaises(ValueError): m.sample_video_latent(None,m.torch.tensor([[float("nan")]]),(1,1,2,2,2),m.torch.tensor([.9,.5]))

 def test_rejects_model_latent_channel_mismatch(self):
  if m.torch is not None:
   class Model:
    latent_channels=8
    condition_dim=4
   with self.assertRaises(ValueError): m.sample_video_latent(Model(),m.torch.zeros(1,4),(1,4,2,2,2),m.torch.tensor([.9,.5]))

 def test_passes_timestep_to_model(self):
  if m.torch is not None:
   seen=[]
   def model(x,c,t):
    seen.append(int(t[0])); return m.torch.zeros_like(x)
   out=m.sample_video_latent(model,m.torch.zeros(1,2),(1,1,2,2,2),m.torch.tensor([.99,.8,.5]),steps=3,seed=7)
   self.assertEqual(tuple(out.shape),(1,1,2,2,2)); self.assertEqual(seen,[2,1,0])
if __name__=="__main__": unittest.main()
