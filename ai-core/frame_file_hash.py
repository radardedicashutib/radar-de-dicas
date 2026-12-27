"""Streaming SHA-256 helpers for local extracted frame files."""
from __future__ import annotations

import hashlib
from pathlib import Path


def sha256_file(path, *, chunk_size=1024 * 1024):
    file_path = Path(path)
    if not file_path.is_file():
        raise ValueError("arquivo não encontrado.")
    if (not isinstance(chunk_size, int) or isinstance(chunk_size, bool)
            or chunk_size < 1):
        raise ValueError("chunk_size inválido.")
    digest = hashlib.sha256()
    size = 0
    with file_path.open("rb") as stream:
        while True:
            chunk = stream.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
    if size == 0:
        raise ValueError("arquivo vazio não pode ser hasheado.")
    return {"sha256": digest.hexdigest(), "size_bytes": size}
