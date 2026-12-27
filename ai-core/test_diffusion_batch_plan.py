import unittest
from diffusion_batch_plan import make_batch_plan
class T(unittest.TestCase):
 def test_batches(self): self.assertEqual(make_batch_plan(5,2),[[0,1],[2,3],[4]])
 def test_drop(self): self.assertEqual(make_batch_plan(5,2,True),[[0,1],[2,3]])
if __name__=="__main__": unittest.main()
