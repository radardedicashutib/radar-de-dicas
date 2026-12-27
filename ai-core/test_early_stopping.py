import unittest
from early_stopping import EarlyStopping
class T(unittest.TestCase):
 def test_patience(self):
  s=EarlyStopping(2); s.update(1); self.assertFalse(s.update(2)["stop"]); self.assertTrue(s.update(3)["stop"])
 def test_improvement(self):
  s=EarlyStopping(2); self.assertTrue(s.update(1)["improved"]); self.assertTrue(s.update(.5)["improved"])
if __name__=="__main__": unittest.main()
