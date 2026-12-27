"""Small auditable record for a planned local video preprocessing operation."""
from __future__ import annotations

import hashlib
import json
from pathlib import PurePosixPath


def build_preprocess_record(*, source_id, source_sha256, sampling_plan, output_width, output_height, pixel_format="rgb24"):
    if not isinstance(source_id, str) or not source_id.strip():
        raise ValueError("source_id obrigatório.")
    if (not isinstance(source_sha256, str) or len(source_sha256) != 64
            or any(c not in "0123456789abcdef" for c in source_sha256)):
        raise ValueError("source_sha256 inválido.")
    for name, value in (("output_width", output_width), ("output_height", output_height)):
        if not isinstance(value, int) or isinstance(value, bool) or value < 8:
            raise ValueError(f"{name} inválido.")
    if output_width * 16 != output_height * 9:
        raise ValueError("saída precisa respeitar proporção 9:16.")
    if pixel_format != "rgb24":
        raise ValueError("pixel_format não suportado.")
    if not hasattr(sampling_plan, "frame_indices") or not sampling_plan.frame_indices:
        raise ValueError("sampling_plan inválido.")
    payload = {
        "schema_version": 1,
        "source_id": source_id.strip(),
        "source_sha256": source_sha256,
        "frame_indices": [list(x) for x in sampling_plan.frame_indices],
        "target_fps": sampling_plan.target_fps,
        "clip_seconds": sampling_plan.clip_seconds,
        "output_width": output_width,
        "output_height": output_height,
        "pixel_format": pixel_format,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    payload["record_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload
