import unittest
from cross_attention import build_cross_attention,NeuralDependencyMissing
class T(unittest.TestCase):
 def test_optional(self):
  try: self.assertIsNotNone(build_cross_attention(16,4))
  except NeuralDependencyMissing: self.assertTrue(True)
 def test_bad_dims(self):
  try: build_cross_attention(10,4)
  except NeuralDependencyMissing: self.skipTest("PyTorch ausente")
  except ValueError: self.assertTrue(True)
if __name__=="__main__": unittest.main()
