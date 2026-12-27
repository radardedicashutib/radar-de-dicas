import unittest
from ema_update import ema_update
class T(unittest.TestCase):
 def test_update(self): self.assertAlmostEqual(ema_update([0],[10],.9)[0],1.0)
 def test_bad_decay(self):
  with self.assertRaises(ValueError): ema_update([0],[1],1)
if __name__=="__main__": unittest.main()
