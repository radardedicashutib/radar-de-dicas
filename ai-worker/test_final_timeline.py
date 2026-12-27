import unittest
from final_timeline import TimelineScene, validate_timeline


class FinalTimelineTests(unittest.TestCase):
    def test_validates_order_and_duration(self):
        report=validate_timeline([TimelineScene("a",0,4,"generated_model"),
                                  TimelineScene("b",4,5,"approved_asset")])
        self.assertEqual(report["duration_seconds"],9)
    def test_rejects_overlap_duplicate_and_untrusted_source(self):
        with self.assertRaises(ValueError):
            validate_timeline([TimelineScene("a",0,4,"generated_model"),TimelineScene("b",3,4,"generated_model")])
        with self.assertRaises(ValueError):
            validate_timeline([TimelineScene("a",0,2,"generated_model"),TimelineScene("a",2,2,"generated_model")])
        with self.assertRaises(ValueError):
            validate_timeline([TimelineScene("a",0,2,"unknown")])


if __name__ == "__main__": unittest.main()
