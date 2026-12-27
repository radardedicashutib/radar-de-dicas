"""Build deterministic metadata batches from validated frame-sequence records."""
from __future__ import annotations

import hashlib
import json


def build_frame_batch_manifest(*, source_id, source_sha256, sequence_id, frame_records, batch_size):
    if not isinstance(source_id, str) or not source_id.strip():
        raise ValueError("source_id obrigatório.")
    if not isinstance(sequence_id, str) or not sequence_id.strip():
        raise ValueError("sequence_id obrigatório.")
    if (not isinstance(source_sha256, str) or len(source_sha256) != 64
            or any(c not in "0123456789abcdef" for c in source_sha256)):
        raise ValueError("source_sha256 inválido.")
    if not isinstance(frame_records, (list, tuple)) or not frame_records:
        raise ValueError("frame_records precisa ser não vazio.")
    if not isinstance(batch_size, int) or isinstance(batch_size, bool) or batch_size < 1:
        raise ValueError("batch_size inválido.")
    normalized = []
    for index, row in enumerate(frame_records):
        if not isinstance(row, dict) or row.get("index") != index:
            raise ValueError("quadros precisam estar ordenados e indexados sem lacunas.")
        path = row.get("path")
        digest = row.get("sha256")
        if not isinstance(path, str) or not path:
            raise ValueError("caminho de quadro ausente.")
        if (not isinstance(digest, str) or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest)):
            raise ValueError("sha256 de quadro inválido.")
        normalized.append({"index": index, "path": path, "sha256": digest})
    batches = [normalized[i:i + batch_size] for i in range(0, len(normalized), batch_size)]
    payload = {"schema_version": 1, "source_id": source_id.strip(),
        "source_sha256": source_sha256, "sequence_id": sequence_id.strip(),
        "frame_count": len(normalized), "batch_size": batch_size, "batches": batches}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    payload["manifest_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload



def verify_frame_batch_manifest(manifest):
    """Verify the canonical manifest digest and basic batch/index consistency."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest precisa ser um objeto.")
    supplied = manifest.get("manifest_sha256")
    if (not isinstance(supplied, str) or len(supplied) != 64
            or any(c not in "0123456789abcdef" for c in supplied)):
        raise ValueError("manifest_sha256 inválido.")
    payload = {key: value for key, value in manifest.items() if key != "manifest_sha256"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    actual = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if actual != supplied:
        raise ValueError("hash do manifesto não confere.")
    batches = payload.get("batches")
    frame_count = payload.get("frame_count")
    if not isinstance(batches, list) or not isinstance(frame_count, int) or isinstance(frame_count, bool):
        raise ValueError("estrutura de lotes inválida.")
    flattened = [row for batch in batches if isinstance(batch, list) for row in batch]
    if len(flattened) != frame_count:
        raise ValueError("quantidade de quadros do manifesto não confere.")
    if any(not isinstance(row, dict) or row.get("index") != i for i, row in enumerate(flattened)):
        raise ValueError("índices do manifesto não são contínuos.")
    return True
