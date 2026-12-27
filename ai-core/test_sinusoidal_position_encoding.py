import unittest,math
from sinusoidal_position_encoding import positional_encoding
class T(unittest.TestCase):
 def test_shape_and_origin(self):
  x=positional_encoding(3,4); self.assertEqual(len(x),3); self.assertAlmostEqual(x[0][0],0); self.assertAlmostEqual(x[0][1],1)
 def test_bad(self):
  with self.assertRaises(ValueError): positional_encoding(0,4)
if __name__=="__main__": unittest.main()
