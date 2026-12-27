import unittest
from conditioning_dropout import should_drop_condition
class T(unittest.TestCase):
 def test_threshold(self): self.assertTrue(should_drop_condition(.1,.2)); self.assertFalse(should_drop_condition(.8,.2))
 def test_bad(self):
  with self.assertRaises(ValueError): should_drop_condition(1,.5)
if __name__=="__main__": unittest.main()
