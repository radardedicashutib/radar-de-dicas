import unittest
import residual_block_3d as m
class T(unittest.TestCase):
 def test_optional_dependency(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_residual_block_3d(16)
  else:
   block=m.build_residual_block_3d(16); x=m.torch.rand(1,16,2,4,4); self.assertEqual(tuple(block(x).shape),tuple(x.shape))
