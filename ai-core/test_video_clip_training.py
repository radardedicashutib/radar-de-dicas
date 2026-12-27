import unittest
from video_clip_training import train_clip_autoencoder
class T(unittest.TestCase):
 def test_invalid_config(self):
  with self.assertRaises(ValueError): train_clip_autoencoder(None,[],[],epochs=0)
if __name__=="__main__": unittest.main()
