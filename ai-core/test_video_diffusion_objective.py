import unittest
import video_diffusion_objective as m
class TestObjective(unittest.TestCase):
 def test_missing_dependency(self):
  if m.torch is None:
   with self.assertRaises(m.NeuralDependencyMissing): m.diffusion_epsilon_loss(None,None,None,None,None)
 def test_shape_validation_when_torch_available(self):
  if m.torch is not None:
   t=m.torch
   model=lambda x,c:x
   with self.assertRaises(ValueError): m.diffusion_epsilon_loss(model,t.zeros(1,2,2,2,2),t.zeros(1,3),t.ones(4),t.tensor([9]))
if __name__=="__main__": unittest.main()
