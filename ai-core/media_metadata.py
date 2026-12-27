"""Safe, dependency-free image metadata reader for dataset curation.

Supports PNG and JPEG dimensions only. It does not fully decode images and
does not assess visual quality, safety, rights, or suitability for training.
"""
from __future__ import annotations

import struct
from pathlib import Path
from typing import Any


def _jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    if not data.startswith(b"\xff\xd8"):
        return None
    pos = 2
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
           0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while pos + 4 <= len(data):
        while pos < len(data) and data[pos] != 0xFF:
            pos += 1
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            return None
        marker = data[pos]
        pos += 1
        if marker in {0xD8, 0xD9} or 0xD0 <= marker <= 0xD7 or marker == 0x01:
            continue
        if pos + 2 > len(data):
            return None
        length = int.from_bytes(data[pos:pos + 2], "big")
        if length < 2 or pos + length > len(data):
            return None
        if marker in sof:
            if length < 7:
                return None
            height, width = struct.unpack(">HH", data[pos + 3:pos + 7])
            return (width, height) if width and height else None
        if marker == 0xDA:
            return None
        pos += length
    return None


def read_image_metadata(path: str | Path) -> dict[str, Any] | None:
    """Return format, width, height and byte size for supported image files."""
    file_path = Path(path)
    try:
        data = file_path.read_bytes()
    except OSError:
        return None

    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
        image_format = "png"
    elif data.startswith(b"\xff\xd8"):
        dimensions = _jpeg_dimensions(data)
        if dimensions is None:
            return None
        width, height = dimensions
        image_format = "jpeg"
    else:
        return None

    if width <= 0 or height <= 0:
        return None
    return {
        "format": image_format,
        "width": width,
        "height": height,
        "bytes": len(data),
        "aspect_ratio": round(width / height, 4),
    }
