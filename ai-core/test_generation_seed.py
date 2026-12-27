import unittest
from generation_seed import validate_seed
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_seed(42),42)
 def test_bool_rejected(self):
  with self.assertRaises(ValueError): validate_seed(True)
if __name__=="__main__": unittest.main()
