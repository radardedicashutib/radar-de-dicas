import unittest
import video_conditioning_encoder as m
class T(unittest.TestCase):
 def test_guard_or_forward(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_video_conditioning_encoder()
  else:
   model=m.build_video_conditioning_encoder(8,8,16); self.assertEqual(tuple(model(m.torch.rand(2,8),m.torch.rand(2,8)).shape),(2,16))
if __name__=="__main__": unittest.main()
