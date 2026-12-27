import unittest
from audio_asset_guard import inspect_audio_asset

class AudioAssetGuardTests(unittest.TestCase):
    def test_recognizes_supported_audio_headers(self):
        self.assertEqual(inspect_audio_asset(b"RIFFxxxxWAVEdata")["format"], "wav")
        self.assertEqual(inspect_audio_asset(b"ID3" + b"x"*20)["format"], "mp3")
        self.assertEqual(inspect_audio_asset(b"fLaC" + b"x"*20)["format"], "flac")
    def test_rejects_unknown_or_invalid_wav(self):
        with self.assertRaises(ValueError): inspect_audio_asset(b"random bytes")
        with self.assertRaises(ValueError): inspect_audio_asset(b"RIFFxxxxNOPE")
    def test_enforces_size_limit(self):
        with self.assertRaises(ValueError): inspect_audio_asset(b"ID3xxxx", max_bytes=3)
if __name__ == "__main__": unittest.main()
