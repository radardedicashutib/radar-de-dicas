import unittest
from timestep_embedding import sinusoidal_embedding
class T(unittest.TestCase):
 def test_dimensions(self): self.assertEqual(len(sinusoidal_embedding(3,7)),7)
 def test_invalid(self):
  with self.assertRaises(ValueError): sinusoidal_embedding(-1,8)
