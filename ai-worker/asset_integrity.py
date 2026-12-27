"""Verify local render inputs by content hash before composition."""
import hashlib
from pathlib import Path

def inspect_asset(path: str | Path, expected_sha256: str, *, max_bytes: int = 50 * 1024 * 1024) -> dict:
    candidate = Path(path)
    if not expected_sha256 or len(expected_sha256) != 64:
        raise ValueError("SHA-256 esperado inválido.")
    if not candidate.is_file():
        raise ValueError("Arquivo de referência não encontrado.")
    size = candidate.stat().st_size
    if size <= 0 or size > max_bytes:
        raise ValueError("Tamanho do arquivo de referência fora do limite.")
    digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
    if digest != expected_sha256.lower():
        raise ValueError("A integridade do arquivo de referência não confere.")
    return {"path": str(candidate), "size_bytes": size, "sha256": digest, "verified": True}
