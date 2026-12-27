import unittest
from gradient_accumulation import accumulation_step
class T(unittest.TestCase):
 def test_boundary(self): self.assertFalse(accumulation_step(0,2,4)); self.assertTrue(accumulation_step(1,2,4))
 def test_last_partial(self): self.assertTrue(accumulation_step(4,3,5))
if __name__=="__main__": unittest.main()
