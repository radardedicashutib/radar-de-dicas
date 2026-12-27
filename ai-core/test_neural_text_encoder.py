import unittest
import neural_text_encoder as m
class T(unittest.TestCase):
 def test_guard_or_forward(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.build_text_encoder(100)
  else:
   model=m.build_text_encoder(100,dim=16); self.assertEqual(tuple(model(m.torch.tensor([[1,2,0]])).shape),(1,16))
if __name__=="__main__": unittest.main()
