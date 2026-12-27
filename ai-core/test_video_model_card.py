import unittest
from video_model_card import build_video_model_card
class TestCard(unittest.TestCase):
 def test_untrained_is_not_claimed_as_generator(self):
  card=build_video_model_card(checkpoint_sha256="a"*64,trained_steps=0,training_dataset_id="none",validation_loss=None)
  self.assertFalse(card["claims"]["generates_real_video"]); self.assertEqual(card["status"],"experimental-untrained-or-unverified")
 def test_rejects_bad_hash(self):
  with self.assertRaises(ValueError): build_video_model_card(checkpoint_sha256="bad",trained_steps=0,training_dataset_id="x",validation_loss=None)
if __name__=="__main__": unittest.main()
