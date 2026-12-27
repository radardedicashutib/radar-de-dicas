"""Validate extracted frame files before batching; metadata-only, no image decoding."""
from __future__ import annotations

from pathlib import Path
from media_metadata import read_image_metadata


def validate_extracted_frames(paths, *, expected_count, expected_width=None, expected_height=None):
    if not isinstance(paths, (list, tuple)) or not paths:
        raise ValueError("paths precisa ser uma sequência não vazia.")
    if not isinstance(expected_count, int) or isinstance(expected_count, bool) or expected_count < 1:
        raise ValueError("expected_count inválido.")
    if len(paths) != expected_count:
        raise ValueError("quantidade de quadros extraídos diferente da esperada.")
    records = []
    dimensions = set()
    for index, raw_path in enumerate(paths):
        path = Path(raw_path)
        if not path.is_file() or path.stat().st_size <= 0:
            raise ValueError(f"quadro ausente ou vazio: {path}")
        metadata = read_image_metadata(path)
        if metadata is None:
            raise ValueError(f"formato ou metadados de imagem inválidos: {path}")
        width, height = metadata["width"], metadata["height"]
        if expected_width is not None and width != expected_width:
            raise ValueError("largura do quadro não corresponde ao esperado.")
        if expected_height is not None and height != expected_height:
            raise ValueError("altura do quadro não corresponde ao esperado.")
        dimensions.add((width, height))
        records.append({"index": index, "path": str(path), **metadata})
    if len(dimensions) != 1:
        raise ValueError("quadros extraídos possuem dimensões inconsistentes.")
    return {"frame_count": len(records), "width": records[0]["width"],
            "height": records[0]["height"], "frames": records}
