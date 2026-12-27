import tempfile,unittest
from video_generation_preflight import generation_preflight
class TestPreflight(unittest.TestCase):
 def test_blocks_without_dependencies_and_checkpoint(self):
  with tempfile.TemporaryDirectory() as d:
   result=generation_preflight(checkpoint_path=d+"/m.pt",manifest_path=d+"/m.json",torch_available=False,cuda_available=False,clip_decoder_available=False,output_directory=d)
   self.assertFalse(result["ready"]); self.assertIn("pytorch-missing",result["errors"]); self.assertIn("checkpoint-missing-or-invalid",result["errors"])
if __name__=="__main__": unittest.main()
