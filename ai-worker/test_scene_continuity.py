import unittest
from scene_continuity import SceneContinuity, validate_scene_continuity

class SceneContinuityTests(unittest.TestCase):
    def scenes(self):
        return [SceneContinuity("a", "a"*64, "presenter-1", "shirt-1"),
                SceneContinuity("b", "a"*64, "presenter-1", "shirt-1")]

    def test_locks_product_and_presenter(self):
        result = validate_scene_continuity(self.scenes())
        self.assertTrue(result["product_locked"])
        self.assertTrue(result["presenter_locked"])

    def test_rejects_product_or_presenter_drift(self):
        rows = self.scenes()
        rows[1] = SceneContinuity("b", "b"*64, "presenter-1", "shirt-1")
        with self.assertRaises(ValueError): validate_scene_continuity(rows)
        rows = self.scenes()
        rows[1] = SceneContinuity("b", "a"*64, "presenter-2", "shirt-1")
        with self.assertRaises(ValueError): validate_scene_continuity(rows)

    def test_rejects_nonvertical_scene(self):
        rows = self.scenes()
        rows[0] = SceneContinuity("a", "a"*64, "presenter-1", "shirt-1", "16:9")
        with self.assertRaises(ValueError): validate_scene_continuity(rows)

if __name__ == "__main__": unittest.main()
