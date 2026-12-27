import unittest
from video_training_batch_manifest import build_frame_batch_manifest


class VideoTrainingBatchManifestTests(unittest.TestCase):
    def test_builds_deterministic_ordered_batches(self):
        rows = [{"index": i, "path": f"frame-{i}.png", "sha256": f"{i:064x}"} for i in range(5)]
        args = dict(source_id="src", source_sha256="a" * 64, sequence_id="seq",
                    frame_records=rows, batch_size=2)
        first = build_frame_batch_manifest(**args)
        self.assertEqual([len(batch) for batch in first["batches"]], [2, 2, 1])
        self.assertEqual(first, build_frame_batch_manifest(**args))

    def test_rejects_bad_sequence_and_hash(self):
        with self.assertRaises(ValueError):
            build_frame_batch_manifest(source_id="src", source_sha256="bad",
                sequence_id="seq", frame_records=[{"index": 0, "path": "x", "sha256": "b" * 64}], batch_size=1)
        with self.assertRaises(ValueError):
            build_frame_batch_manifest(source_id="src", source_sha256="a" * 64,
                sequence_id="seq", frame_records=[{"index": 1, "path": "x", "sha256": "b" * 64}], batch_size=1)


if __name__ == "__main__":
    unittest.main()
