import unittest
from prompt_tokenizer import tokenize
class T(unittest.TestCase):
 def test_portuguese(self): self.assertEqual(tokenize("Câmera 4K!"),["câmera","4k","!"])
 def test_type(self):
  with self.assertRaises(TypeError): tokenize(4)
if __name__=="__main__": unittest.main()
