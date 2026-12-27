import unittest
import temporal_attention as m
class T(unittest.TestCase):
 def test_optional_dependency(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_temporal_attention(32)
  else:
   layer=m.build_temporal_attention(32,4); x=m.torch.rand(1,32,3,4,4); self.assertEqual(tuple(layer(x).shape),tuple(x.shape))
