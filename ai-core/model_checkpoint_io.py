"""Safe local state-dict checkpoint IO; no downloads and no executable pickle loading."""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def write_checkpoint_manifest(checkpoint_path, manifest_path, *, model_id, model_version, architecture):
    path = Path(checkpoint_path).resolve()
    if not path.is_file():
        raise ValueError("Checkpoint local não encontrado.")
    if not all(isinstance(value, str) and value.strip() for value in (model_id, model_version, architecture)):
        raise ValueError("Identificação do modelo incompleta.")
    payload = {
        "schema_version": 1,
        "model_id": model_id,
        "model_version": model_version,
        "architecture": architecture,
        "checkpoint_file": path.name,
        "sha256": sha256_file(path),
    }
    target = Path(manifest_path).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    return payload

def verify_checkpoint(checkpoint_path, manifest_path):
    try:
        path = Path(checkpoint_path).expanduser().resolve()
        manifest = json.loads(Path(manifest_path).expanduser().resolve().read_text(encoding="utf-8"))
        if not path.is_file() or not isinstance(manifest, dict):
            return False
        if manifest.get("schema_version") != 1:
            return False
        for field in ("model_id", "model_version", "architecture", "checkpoint_file"):
            if not isinstance(manifest.get(field), str) or not manifest[field].strip():
                return False
        if manifest["checkpoint_file"] != path.name:
            return False
        expected = manifest.get("sha256")
        if not isinstance(expected, str) or re.fullmatch(r"[0-9a-f]{64}", expected) is None:
            return False
        return sha256_file(path) == expected
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return False
