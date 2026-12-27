import unittest
from model_safety_policy import ModelSafetyPolicy, validate_model_safety

class ModelSafetyPolicyTests(unittest.TestCase):
    def test_accepts_offline_hashed_model_policy(self):
        self.assertFalse(validate_model_safety(ModelSafetyPolicy())["network"])
    def test_rejects_network_remote_code_or_unhashed_weights(self):
        for policy in (ModelSafetyPolicy(allow_network=True),ModelSafetyPolicy(allow_remote_code=True),
                       ModelSafetyPolicy(require_checkpoint_hashes=False)):
            with self.assertRaises(ValueError): validate_model_safety(policy)
if __name__ == "__main__": unittest.main()
