import unittest
from inference_request import InferenceRequest, validate_inference_request

class InferenceRequestTests(unittest.TestCase):
    def req(self, **kw):
        data=dict(request_id="r1",prompt="show product",product_reference_sha256="a"*64,
                  seed=5,duration_seconds=5)
        data.update(kw); return InferenceRequest(**data)
    def test_accepts_valid_request(self):
        self.assertEqual(validate_inference_request(self.req())["resolution"],"576x1024")
    def test_rejects_invalid_hash_seed_and_format(self):
        for req in (self.req(product_reference_sha256="bad"),self.req(seed=True),self.req(width=720)):
            with self.assertRaises(ValueError): validate_inference_request(req)
    def test_rejects_invalid_duration_and_prompt(self):
        with self.assertRaises(ValueError): validate_inference_request(self.req(duration_seconds=1))
        with self.assertRaises(ValueError): validate_inference_request(self.req(prompt=""))
if __name__ == "__main__": unittest.main()
