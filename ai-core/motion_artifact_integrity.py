"""Integrity envelope for saved motion-model JSON artifacts."""
import hashlib
import json
from pathlib import Path
from typing import Any


def write_integrity_envelope(artifact_path: str | Path, envelope_path: str | Path) -> dict[str, Any]:
    raw=Path(artifact_path).read_bytes()
    result={"algorithm":"sha256","sha256":hashlib.sha256(raw).hexdigest(),"size_bytes":len(raw)}
    Path(envelope_path).write_text(json.dumps(result,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    return result


def verify_integrity(artifact_path: str | Path, envelope_path: str | Path) -> bool:
    expected=json.loads(Path(envelope_path).read_text(encoding="utf-8"))
    raw=Path(artifact_path).read_bytes()
    if not isinstance(expected,dict) or expected.get("algorithm")!="sha256":
        raise ValueError("Envelope de integridade inválido.")
    return expected.get("size_bytes")==len(raw) and expected.get("sha256")==hashlib.sha256(raw).hexdigest()
