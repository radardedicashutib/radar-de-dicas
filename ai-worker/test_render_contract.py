import unittest
from render_contract import RenderContract, validate_render_contract

class RenderContractTests(unittest.TestCase):
    def test_accepts_vertical_commercial_timeline(self):
        result = validate_render_contract(RenderContract(), [3, 5, 4])
        self.assertEqual(result["duration_seconds"], 12)
        self.assertEqual(result["fps"], 30)

    def test_rejects_landscape_and_excessive_scene(self):
        with self.assertRaises(ValueError):
            validate_render_contract(RenderContract(width=1024, height=576), [4])
        with self.assertRaises(ValueError):
            validate_render_contract(RenderContract(), [13])

    def test_rejects_too_many_scenes_and_boolean_duration(self):
        with self.assertRaises(ValueError):
            validate_render_contract(RenderContract(max_scenes=2), [2, 2, 2])
        with self.assertRaises(ValueError):
            validate_render_contract(RenderContract(), [True])

if __name__ == "__main__": unittest.main()
