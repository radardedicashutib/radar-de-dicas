import unittest
from attention_mask import token_attention_mask
class T(unittest.TestCase):
 def test_pad(self): self.assertEqual(token_attention_mask([2,3,0]),[True,True,False])
 def test_empty(self):
  with self.assertRaises(ValueError): token_attention_mask([])
if __name__=="__main__": unittest.main()
