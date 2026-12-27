import unittest
from training_config import TrainingConfig,validate_training_config
class T(unittest.TestCase):
 def test_valid(self): self.assertEqual(validate_training_config(TrainingConfig(.001,4,2,7)).seed,7)
 def test_bad(self):
  with self.assertRaises(ValueError): validate_training_config(TrainingConfig(0,4,2,7))
if __name__=="__main__": unittest.main()
