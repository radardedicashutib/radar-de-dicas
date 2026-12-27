import unittest
from scene_output_quality import validate_scene_quality

class SceneOutputQualityTests(unittest.TestCase):
    def test_accepts_valid_scene_metadata(self):
        m={"codec":"h264","width":576,"height":1024,"duration_seconds":5,"has_video":True}
        self.assertTrue(validate_scene_quality(m,expected_duration=5)["valid"])
    def test_rejects_wrong_codec_resolution_or_duration(self):
        base={"codec":"h264","width":576,"height":1024,"duration_seconds":5,"has_video":True}
        for key,value in (("codec","hevc"),("width",1920),("duration_seconds",8),("has_video",False)):
            bad=dict(base); bad[key]=value
            with self.assertRaises(ValueError): validate_scene_quality(bad,expected_duration=5)
if __name__ == "__main__": unittest.main()
