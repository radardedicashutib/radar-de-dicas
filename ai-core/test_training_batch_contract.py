import unittest
from training_batch_contract import validate_training_batch
class T(unittest.TestCase):
 def test_valid(self):
  x=validate_training_batch(clips=[1],token_ids=[[2,3]],reference_hashes=["a"*64]); self.assertEqual(x["batch_size"],1)
 def test_mismatch(self):
  with self.assertRaises(ValueError): validate_training_batch(clips=[1],token_ids=[],reference_hashes=[])
if __name__=="__main__": unittest.main()
