import unittest
from subtitle_builder import Caption, build_srt


class SubtitleBuilderTests(unittest.TestCase):
    def test_builds_srt_timestamps(self):
        result=build_srt([Caption(0,2.5,"Olá, Brasil!")])
        self.assertIn("00:00:00,000 --> 00:00:02,500",result)
        self.assertIn("Olá, Brasil!",result)
    def test_rejects_overlapping_or_empty_caption(self):
        with self.assertRaises(ValueError):
            build_srt([Caption(0,2,"A"),Caption(1,3,"B")])
        with self.assertRaises(ValueError): build_srt([Caption(0,1," ")])


if __name__ == "__main__": unittest.main()
