import unittest
from video_generation_pipeline import generate_video_latent,VideoGenerationNotReady
class TestPipeline(unittest.TestCase):
 def test_blocks_unverified_checkpoint(self):
  with self.assertRaises(VideoGenerationNotReady): generate_video_latent(denoiser=object(),condition=object(),latent_shape=(1,1,2,2,2),alpha_bars=object(),checkpoint_verified=False)
if __name__=="__main__": unittest.main()
