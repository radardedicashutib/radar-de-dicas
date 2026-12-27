import unittest
from latent_statistics import summarize_latents
class T(unittest.TestCase):
 def test_summary(self): self.assertEqual(summarize_latents([1,3])["mean"],2)
 def test_empty(self):
  with self.assertRaises(ValueError): summarize_latents([])
if __name__=="__main__": unittest.main()
