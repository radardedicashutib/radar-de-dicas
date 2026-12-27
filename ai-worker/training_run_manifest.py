"""Create a reproducible record for an actual training run."""
import hashlib
import json

def build_training_manifest(*, config: dict, dataset_sha256: str,
                            code_revision: str, started_at: str) -> dict:
    if not isinstance(config,dict) or not config:
        raise ValueError("Configuração de treino ausente.")
    if len(dataset_sha256)!=64 or any(c not in "0123456789abcdef" for c in dataset_sha256.lower()):
        raise ValueError("Hash do dataset inválido.")
    if not code_revision.strip() or not started_at.strip():
        raise ValueError("Revisão do código e início do treino são obrigatórios.")
    payload={"schema_version":1,"config":config,"dataset_sha256":dataset_sha256.lower(),
             "code_revision":code_revision,"started_at":started_at}
    payload["manifest_sha256"]=hashlib.sha256(
        json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    return payload
