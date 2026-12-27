import unittest
from video_generation_quality import assess_latent_video
class Shape:
 shape=(1,4,3,8,8)
 def __iter__(self): return iter([0.0,1.0,-1.0])
class TestQuality(unittest.TestCase):
 def test_checks_shape_and_values(self):
  result=assess_latent_video(Shape()); self.assertTrue(result["valid"]); self.assertEqual(result["shape"],[1,4,3,8,8])
 def test_rejects_bad_shape(self):
  with self.assertRaises(ValueError): assess_latent_video([1,2])
if __name__=="__main__": unittest.main()
