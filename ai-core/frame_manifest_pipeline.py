"""Create a verified training manifest from local extracted frame files."""
from __future__ import annotations

from frame_dataset_builder import build_hashed_frame_records
from video_training_batch_manifest import build_frame_batch_manifest, verify_frame_batch_manifest


def build_verified_local_training_manifest(*, source_id, source_sha256, sequence_id,
                                           frame_paths, batch_size,
                                           expected_width=None, expected_height=None):
    records = build_hashed_frame_records(
        frame_paths, expected_count=len(frame_paths),
        expected_width=expected_width, expected_height=expected_height,
    )
    manifest = build_frame_batch_manifest(
        source_id=source_id, source_sha256=source_sha256,
        sequence_id=sequence_id, frame_records=records["frames"],
        batch_size=batch_size,
    )
    verify_frame_batch_manifest(manifest)
    return {
        "manifest": manifest,
        "frame_dimensions": {"width": records["width"], "height": records["height"]},
        "frame_count": records["frame_count"],
    }
