import unittest
from clip_normalization import normalize_rgb
class T(unittest.TestCase):
 def test_values(self): self.assertEqual(normalize_rgb([0,127.5,255]),[0,.5,1])
 def test_out_of_range(self):
  with self.assertRaises(ValueError): normalize_rgb([256])
if __name__=="__main__": unittest.main()
