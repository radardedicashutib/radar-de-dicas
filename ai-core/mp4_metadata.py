"""Bounded MP4 metadata reader using only Python's standard library.

Reads MP4 box headers and selected metadata without loading the full video.
It reports movie duration and dimensions for a track marked as video. It does
not decode frames, inspect codecs, or certify file integrity/visual quality.
"""
from __future__ import annotations

import struct
from pathlib import Path
from typing import BinaryIO, Iterator


def _boxes(stream: BinaryIO, start: int, end: int) -> Iterator[tuple[bytes, int, int]]:
    pos = start
    while pos + 8 <= end:
        stream.seek(pos)
        header = stream.read(8)
        if len(header) != 8:
            return
        size32, kind = struct.unpack(">I4s", header)
        header_size = 8
        if size32 == 1:
            extended = stream.read(8)
            if len(extended) != 8:
                return
            size = struct.unpack(">Q", extended)[0]
            header_size = 16
        elif size32 == 0:
            size = end - pos
        else:
            size = size32
        if size < header_size or pos + size > end:
            return
        yield kind, pos + header_size, pos + size
        pos += size


def _movie_duration(stream: BinaryIO, start: int, end: int) -> float | None:
    for kind, payload, box_end in _boxes(stream, start, end):
        if kind != b"mvhd":
            continue
        stream.seek(payload)
        head = stream.read(32)
        if len(head) < 20:
            return None
        version = head[0]
        if version == 0 and len(head) >= 20:
            timescale = struct.unpack(">I", head[12:16])[0]
            duration = struct.unpack(">I", head[16:20])[0]
        elif version == 1 and len(head) >= 32:
            timescale = struct.unpack(">I", head[20:24])[0]
            duration = struct.unpack(">Q", head[24:32])[0]
        else:
            return None
        return duration / timescale if timescale else None
    return None


def _track_metadata(stream: BinaryIO, start: int, end: int) -> tuple[int, int] | None:
    handler = None
    tkhd_bounds = None
    for kind, payload, box_end in _boxes(stream, start, end):
        if kind == b"mdia":
            for child, child_payload, child_end in _boxes(stream, payload, box_end):
                if child == b"hdlr":
                    stream.seek(child_payload + 8)
                    handler = stream.read(4)
        elif kind == b"tkhd":
            tkhd_bounds = (payload, box_end)
    if handler != b"vide" or tkhd_bounds is None:
        return None
    payload, box_end = tkhd_bounds
    stream.seek(max(payload, box_end - 8))
    raw = stream.read(8)
    if len(raw) != 8:
        return None
    width_fixed, height_fixed = struct.unpack(">II", raw)
    width, height = width_fixed >> 16, height_fixed >> 16
    return (width, height) if width > 0 and height > 0 else None


def read_mp4_metadata(path: str | Path) -> dict[str, int | float | str] | None:
    file_path = Path(path)
    try:
        with file_path.open("rb") as stream:
            file_size = file_path.stat().st_size
            top = list(_boxes(stream, 0, file_size))
            moov = next((box for box in top if box[0] == b"moov"), None)
            if moov is None:
                return None
            _, moov_start, moov_end = moov
            duration = _movie_duration(stream, moov_start, moov_end)
            dimensions = None
            for kind, payload, box_end in _boxes(stream, moov_start, moov_end):
                if kind == b"trak":
                    dimensions = _track_metadata(stream, payload, box_end)
                    if dimensions:
                        break
            if duration is None or dimensions is None:
                return None
            width, height = dimensions
            return {
                "format": "mp4",
                "width": width,
                "height": height,
                "duration_seconds": round(duration, 3),
                "bytes": file_size,
                "aspect_ratio": round(width / height, 4),
            }
    except (OSError, struct.error, OverflowError):
        return None
