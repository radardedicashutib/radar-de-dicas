import unittest
import video_conditioned_denoiser as m
class TestVideoConditionedDenoiser(unittest.TestCase):
 def test_dependency_guard_or_forward(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_video_conditioned_denoiser()
  else:
   model=m.build_video_conditioned_denoiser(8,16,16)
   out=model(m.torch.randn(2,8,3,8,8),m.torch.randn(2,16)); self.assertEqual(tuple(out.shape),(2,8,3,8,8))
 def test_rejects_bad_condition(self):
  if m.torch is not None:
   model=m.build_video_conditioned_denoiser(8,16,16)
   with self.assertRaises(ValueError): model(m.torch.randn(2,8,3,8,8),m.torch.randn(1,16))
if __name__=="__main__": unittest.main()
