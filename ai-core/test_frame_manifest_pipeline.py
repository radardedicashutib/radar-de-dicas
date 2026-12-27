import tempfile
import unittest
from pathlib import Path
from frame_manifest_pipeline import build_verified_local_training_manifest


def png():
    data = bytearray(24)
    data[:8] = b"\x89PNG\r\n\x1a\n"
    data[8:12] = (13).to_bytes(4, "big")
    data[12:16] = b"IHDR"
    data[16:20] = (16).to_bytes(4, "big")
    data[20:24] = (16).to_bytes(4, "big")
    return bytes(data)


class FrameManifestPipelineTests(unittest.TestCase):
    def test_builds_verified_manifest_from_files(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for i in range(3):
                path = Path(folder) / f"{i}.png"
                path.write_bytes(png())
                paths.append(path)
            result = build_verified_local_training_manifest(
                source_id="source", source_sha256="a" * 64, sequence_id="seq",
                frame_paths=paths, batch_size=2, expected_width=16, expected_height=16,
            )
            self.assertEqual(result["frame_count"], 3)
            self.assertEqual([len(x) for x in result["manifest"]["batches"]], [2, 1])

    def test_rejects_empty_frame_list(self):
        with self.assertRaises(ValueError):
            build_verified_local_training_manifest(
                source_id="source", source_sha256="a" * 64, sequence_id="seq",
                frame_paths=[], batch_size=2,
            )


if __name__ == "__main__":
    unittest.main()
