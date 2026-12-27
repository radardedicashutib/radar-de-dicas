"""Build auditable frame records from locally extracted image files."""
from __future__ import annotations

from extracted_frame_validator import validate_extracted_frames
from frame_file_hash import sha256_file


def build_hashed_frame_records(paths, *, expected_count, expected_width=None, expected_height=None):
    validation = validate_extracted_frames(
        paths, expected_count=expected_count,
        expected_width=expected_width, expected_height=expected_height,
    )
    records = []
    for frame in validation["frames"]:
        digest = sha256_file(frame["path"])
        records.append({
            "index": frame["index"],
            "path": frame["path"],
            "width": frame["width"],
            "height": frame["height"],
            "format": frame["format"],
            "sha256": digest["sha256"],
            "size_bytes": digest["size_bytes"],
        })
    return {
        "frame_count": len(records),
        "width": validation["width"],
        "height": validation["height"],
        "frames": records,
    }
