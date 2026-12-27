import unittest
from diffusion_loss_weight import validate_loss_weights
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_loss_weights([1,2],2),[1,2])
 def test_bad(self):
  with self.assertRaises(ValueError): validate_loss_weights([0],1)
if __name__=="__main__": unittest.main()
