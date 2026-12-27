import unittest
import diffusion_training_step as m
class T(unittest.TestCase):
 def test_optional_dependency(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.epsilon_prediction_loss(None,None,None,None)
  else:
   t=m.torch; x=t.rand(1,2,2,2,2); loss=m.epsilon_prediction_loss(lambda a,ts:a,x,None,x); self.assertEqual(float(loss),0.0)
