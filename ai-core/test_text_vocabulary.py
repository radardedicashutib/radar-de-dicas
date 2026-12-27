import unittest
from text_vocabulary import build_vocabulary,validate_vocabulary
class T(unittest.TestCase):
 def test_build(self):
  v=build_vocabulary(["oferta oferta tênis"]); self.assertEqual(v["tokens"][:3],["<pad>","<unk>","<bos>"]); self.assertIn("oferta",v["tokens"])
 def test_bad(self):
  with self.assertRaises(ValueError): validate_vocabulary({})
if __name__=="__main__": unittest.main()
