import unittest
from model_parameter_count import count_parameters
class T(unittest.TestCase):
 def test_count(self): self.assertEqual(count_parameters([{"shape":[2,3]},{"shape":[4],"trainable":False}]),{"trainable":6,"frozen":4,"total":10})
 def test_bad(self):
  with self.assertRaises(ValueError): count_parameters([{"shape":[0]}])
if __name__=="__main__": unittest.main()
