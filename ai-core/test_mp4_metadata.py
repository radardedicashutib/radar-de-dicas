import struct
import tempfile
import unittest
from pathlib import Path

from mp4_metadata import read_mp4_metadata


def box(kind, payload):
    return struct.pack(">I4s", len(payload) + 8, kind) + payload


def make_mp4():
    mvhd = bytes([0]) + b"\x00\x00\x00" + struct.pack(">IIII", 0, 0, 1000, 12500) + b"\x00" * 20
    hdlr = b"\x00" * 8 + b"vide" + b"\x00" * 12
    mdia = box(b"mdia", box(b"hdlr", hdlr))
    tkhd_payload = b"\x00" * 76 + struct.pack(">II", 1080 << 16, 1920 << 16)
    trak = box(b"trak", box(b"tkhd", tkhd_payload) + mdia)
    moov = box(b"moov", box(b"mvhd", mvhd) + trak)
    return box(b"ftyp", b"isom\x00\x00\x02\x00isom") + moov


class Mp4MetadataTests(unittest.TestCase):
    def test_reads_duration_and_video_dimensions(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "clip.mp4"
            path.write_bytes(make_mp4())
            result = read_mp4_metadata(path)
            self.assertEqual(result["format"], "mp4")
            self.assertEqual(result["width"], 1080)
            self.assertEqual(result["height"], 1920)
            self.assertEqual(result["duration_seconds"], 12.5)

    def test_rejects_missing_or_incomplete_mp4(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "clip.mp4"
            self.assertIsNone(read_mp4_metadata(path))
            path.write_bytes(box(b"ftyp", b"isom") + box(b"moov", b""))
            self.assertIsNone(read_mp4_metadata(path))


if __name__ == "__main__":
    unittest.main()
