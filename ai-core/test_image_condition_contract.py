import unittest
from image_condition_contract import ImageCondition,validate_image_condition
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_image_condition(ImageCondition(720,1280,sha256="a"*64)).width,720)
 def test_bad_hash(self):
  with self.assertRaises(ValueError): validate_image_condition(ImageCondition(720,1280,sha256="bad"))
if __name__=="__main__": unittest.main()
