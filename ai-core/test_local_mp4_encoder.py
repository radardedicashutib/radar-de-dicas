import tempfile,unittest
from local_mp4_encoder import encode_mp4
class T(unittest.TestCase):
 def test_rejects_bad_fps(self):
  with self.assertRaises(ValueError): encode_mp4("/tmp/no","/tmp/out.mp4",fps=0)
if __name__=="__main__": unittest.main()
