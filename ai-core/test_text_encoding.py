import unittest
from text_encoding import encode_tokens
class T(unittest.TestCase):
 def test_padding_and_unknown(self):
  v={"schema_version":1,"tokens":["<pad>","<unk>","<bos>","bom"]}
  self.assertEqual(encode_tokens(["bom","x"],v,max_length=4),[2,3,1,0])
 def test_invalid_length(self):
  with self.assertRaises(ValueError): encode_tokens([],{"schema_version":1,"tokens":["<pad>","<unk>","<bos>"]},max_length=0)
if __name__=="__main__": unittest.main()
