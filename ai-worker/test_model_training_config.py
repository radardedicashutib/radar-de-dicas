import unittest
from model_training_config import TrainingConfig, validate_training_config

class TrainingConfigTests(unittest.TestCase):
    def config(self, **kw):
        data=dict(dataset_manifest="manifest.json",output_directory="checkpoints",seed=10,
                  epochs=20,batch_size=1,learning_rate=0.0001,precision="fp32")
        data.update(kw); return TrainingConfig(**data)
    def test_accepts_small_reproducible_config(self):
        self.assertTrue(validate_training_config(self.config())["valid"])
    def test_rejects_bad_learning_rate_and_precision(self):
        with self.assertRaises(ValueError): validate_training_config(self.config(learning_rate=1))
        with self.assertRaises(ValueError): validate_training_config(self.config(precision="int8"))
    def test_rejects_boolean_seed_and_empty_paths(self):
        with self.assertRaises(ValueError): validate_training_config(self.config(seed=True))
        with self.assertRaises(ValueError): validate_training_config(self.config(dataset_manifest=""))
if __name__ == "__main__": unittest.main()
