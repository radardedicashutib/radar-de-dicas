import unittest
from video_clip_decoder import decode_video_latent
class Dummy:
 def decode(self,x): return x
class T(unittest.TestCase):
 def test_rejects_wrong_channels(self):
  class X: ndim=5
  with self.assertRaises(ValueError): decode_video_latent(Dummy(),X())
if __name__=="__main__": unittest.main()
