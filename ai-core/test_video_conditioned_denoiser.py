import unittest
import video_conditioned_denoiser as m
class TestVideoConditionedDenoiser(unittest.TestCase):
 def test_dependency_guard_or_forward(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_video_conditioned_denoiser()
  else:
   default_model=m.build_video_conditioned_denoiser()
   self.assertEqual(default_model.latent_channels,64)
   model=m.build_video_conditioned_denoiser(8,16,16)
   x=m.torch.randn(2,8,3,8,8); c=m.torch.randn(2,16); ts=m.torch.tensor([2,5])
   out=model(x,c,ts); self.assertEqual(tuple(out.shape),(2,8,3,8,8))
   self.assertFalse(m.torch.allclose(model(x,c,ts),model(x,c,ts+1)))
 def test_rejects_non_finite_inputs(self):
  if m.torch is not None:
   model=m.build_video_conditioned_denoiser(8,16,16)
   x=m.torch.randn(2,8,3,8,8); c=m.torch.randn(2,16); c[0,0]=float("nan")
   with self.assertRaises(ValueError): model(x,c,m.torch.tensor([1,2]))

 def test_rejects_bad_condition_and_missing_timestep(self):
  if m.torch is not None:
   model=m.build_video_conditioned_denoiser(8,16,16); x=m.torch.randn(2,8,3,8,8)
   with self.assertRaises(ValueError): model(x,m.torch.randn(1,16),m.torch.tensor([1,2]))
   with self.assertRaises(ValueError): model(x,m.torch.randn(2,16))
if __name__=="__main__": unittest.main()
