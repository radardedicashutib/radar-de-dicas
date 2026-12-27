import unittest
from video_training_step import train_video_diffusion_step
class TestTrainStep(unittest.TestCase):
 def test_rejects_invalid_clip_norm(self):
  with self.assertRaises(ValueError): train_video_diffusion_step(None,None,None,None,None,None,max_grad_norm=0)
if __name__=="__main__": unittest.main()
