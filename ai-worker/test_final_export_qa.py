import unittest
from final_export_qa import validate_final_export


class FinalExportQATests(unittest.TestCase):
    def test_accepts_professional_vertical_export(self):
        report=validate_final_export({"codec":"h264","width":576,"height":1024,"duration_seconds":29.5,
            "audio_streams":1,"size_bytes":500000},expected_duration=30)
        self.assertTrue(report["passed"])
    def test_rejects_missing_audio_wrong_resolution_or_duration(self):
        base={"codec":"h264","width":576,"height":1024,"duration_seconds":30,"audio_streams":0,"size_bytes":500000}
        with self.assertRaises(ValueError): validate_final_export(base,expected_duration=30)
        base["audio_streams"]=1; base["width"]=720
        with self.assertRaises(ValueError): validate_final_export(base,expected_duration=30)
        base["width"]=576; base["duration_seconds"]=50
        with self.assertRaises(ValueError): validate_final_export(base,expected_duration=30)


if __name__ == "__main__": unittest.main()
