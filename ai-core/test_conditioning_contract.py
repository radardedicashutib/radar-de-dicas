import unittest
from conditioning_contract import *
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_conditioning(DiffusionConditioning("demo","a"*64)).guidance_scale,1)
 def test_bad_hash(self):
  with self.assertRaises(ValueError): validate_conditioning(DiffusionConditioning("demo","x"))
