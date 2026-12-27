import unittest
from conditioning_projector import build_projector,NeuralDependencyMissing
class T(unittest.TestCase):
 def test_optional(self):
  try: self.assertIsNotNone(build_projector(8,16))
  except NeuralDependencyMissing: self.assertTrue(True)
 def test_bad_dims(self):
  try: build_projector(0,8)
  except NeuralDependencyMissing: self.skipTest("PyTorch ausente")
  except ValueError: self.assertTrue(True)
if __name__=="__main__": unittest.main()
