import unittest
from gradient_clip import clip_gradients,NeuralDependencyMissing
class T(unittest.TestCase):
 def test_missing_or_positive(self):
  try:
   import torch
  except ImportError:
   with self.assertRaises(NeuralDependencyMissing): clip_gradients([],1)
  else:
   with self.assertRaises(ValueError): clip_gradients([],1)
 def test_bad_norm_if_torch(self):
  try: import torch
  except ImportError: self.skipTest("PyTorch ausente")
  with self.assertRaises(ValueError): clip_gradients([],0)
if __name__=="__main__": unittest.main()
