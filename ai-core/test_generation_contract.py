import unittest
from generation_contract import *
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_generation_request(LatentVideoRequest(576,1024,24,12,3,"a"*64,"product demo")).fps,12)
 def test_bad_aspect(self):
  with self.assertRaises(ValueError): validate_generation_request(LatentVideoRequest(512,512,24,12,3,"a"*64,"demo"))
