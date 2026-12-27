import unittest
from conditioning_batch import validate_condition_batch
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_condition_batch(["produto"],["a"*64]),1)
 def test_mismatch(self):
  with self.assertRaises(ValueError): validate_condition_batch(["a"],[])
if __name__=="__main__": unittest.main()
