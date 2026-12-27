"""Minimal media signature checks for dataset curation (standard library only).

This checks container/file signatures, not decodability, visual quality,
duration, resolution, safety, or legal suitability.
"""
from __future__ import annotations

from pathlib import Path


def detect_media_format(path: str | Path) -> str | None:
    file_path = Path(path)
    try:
        with file_path.open("rb") as stream:
            head = stream.read(32)
    except OSError:
        return None

    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        return "webp"
    if len(head) >= 12 and head[4:8] == b"ftyp":
        return "mp4"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "webm"
    return None


def validate_media_signature(path: str | Path, media_type: str) -> tuple[bool, str]:
    """Return whether a file signature matches declared image/video type."""
    detected = detect_media_format(path)
    if detected is None:
        return False, "Formato de mídia não reconhecido ou arquivo ilegível."
    allowed = {"image": {"jpeg", "png", "webp"}, "video": {"mp4", "webm"}}
    if media_type not in allowed:
        return False, "Tipo declarado precisa ser image ou video."
    if detected not in allowed[media_type]:
        return False, f"Arquivo identificado como {detected}, mas declarado como {media_type}."
    return True, detected
