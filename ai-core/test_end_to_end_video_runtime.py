import unittest
from end_to_end_video_runtime import generate_local_mp4
from video_generation_pipeline import VideoGenerationNotReady
class T(unittest.TestCase):
 def test_blocks_unverified_checkpoint(self):
  with self.assertRaises(VideoGenerationNotReady):
   generate_local_mp4(denoiser=1,condition=1,latent_shape=(1,1,2,2,2),alpha_bars=1,checkpoint_verified=False,autoencoder=1,frame_directory="/tmp/f",output_path="/tmp/o.mp4")
if __name__=="__main__": unittest.main()
