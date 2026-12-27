import unittest
from validation_monitor import select_best_epoch
class T(unittest.TestCase):
 def test_best(self): self.assertEqual(select_best_epoch([{"epoch":1,"loss":2},{"epoch":2,"loss":1}])["epoch"],2)
 def test_missing(self):
  with self.assertRaises(ValueError): select_best_epoch([{"epoch":1}])
if __name__=="__main__": unittest.main()
