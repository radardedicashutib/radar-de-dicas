import tempfile,unittest
from pathlib import Path
from video_checkpoint_loader import load_verified_state_dict,CheckpointRejected
class T(unittest.TestCase):
 def test_rejects_missing_checkpoint(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(CheckpointRejected): load_verified_state_dict(None,Path(d)/"x",Path(d)/"m")
if __name__=="__main__": unittest.main()
