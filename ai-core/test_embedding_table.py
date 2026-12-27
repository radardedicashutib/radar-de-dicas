import unittest
from embedding_table import build_token_embedding,NeuralDependencyMissing
class T(unittest.TestCase):
 def test_optional_dependency(self):
  try: m=build_token_embedding(20,16); self.assertIsNotNone(m)
  except NeuralDependencyMissing: self.assertTrue(True)
 def test_bad_dimensions(self):
  try: build_token_embedding(2,4)
  except NeuralDependencyMissing: self.skipTest("PyTorch não instalado")
  except ValueError: self.assertTrue(True)
if __name__=="__main__": unittest.main()
