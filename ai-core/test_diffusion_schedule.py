import unittest
from diffusion_schedule import linear_beta_schedule,add_noise
class T(unittest.TestCase):
 def test_schedule_and_noise(self):
  s=linear_beta_schedule(10); self.assertEqual(s["steps"],10); self.assertEqual(len(add_noise([1,2],[0,0],0,s)),2)
 def test_bad(self):
  with self.assertRaises(ValueError): linear_beta_schedule(1)
