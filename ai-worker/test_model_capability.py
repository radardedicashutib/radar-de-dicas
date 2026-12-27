import unittest
from model_capability import ModelCapabilities, validate_capabilities

class ModelCapabilityTests(unittest.TestCase):
    def cap(self, **kw):
        data=dict(model_id="robo-video",version="0.1",image_conditioned=True,
                  video_output=True,max_width=576,max_height=1024,max_frames=120,supported_fps=(24,30))
        data.update(kw); return ModelCapabilities(**data)
    def test_accepts_required_capabilities(self):
        self.assertTrue(validate_capabilities(self.cap())["supports_product_reference"])
    def test_rejects_missing_conditioning_or_resolution(self):
        with self.assertRaises(ValueError): validate_capabilities(self.cap(image_conditioned=False))
        with self.assertRaises(ValueError): validate_capabilities(self.cap(max_height=512))
    def test_rejects_invalid_fps(self):
        with self.assertRaises(ValueError): validate_capabilities(self.cap(supported_fps=(60,)))
if __name__ == "__main__": unittest.main()
