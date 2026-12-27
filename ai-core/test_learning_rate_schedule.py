import unittest
from learning_rate_schedule import learning_rate_at
class T(unittest.TestCase):
 def test_warmup(self): self.assertAlmostEqual(learning_rate_at(0,10,.1,2),.05)
 def test_invalid(self):
  with self.assertRaises(ValueError): learning_rate_at(10,10,.1)
if __name__=="__main__": unittest.main()
