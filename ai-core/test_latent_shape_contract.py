import unittest
from latent_shape_contract import validate_latent_shape
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_latent_shape((1,8,4,16,16),8),(1,8,4,16,16))
 def test_bad(self):
  with self.assertRaises(ValueError): validate_latent_shape((1,4,4,8,8),8)
if __name__=="__main__": unittest.main()
