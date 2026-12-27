import unittest
from experiment_seed_stream import derive_seed
class T(unittest.TestCase):
 def test_stable_and_separate(self): self.assertEqual(derive_seed(7,"train"),derive_seed(7,"train")); self.assertNotEqual(derive_seed(7,"train"),derive_seed(7,"val"))
 def test_bad(self):
  with self.assertRaises(ValueError): derive_seed(-1,"train")
if __name__=="__main__": unittest.main()
