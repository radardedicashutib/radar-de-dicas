"""Fail-closed readiness contract for a self-hosted model runtime."""
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class LocalRuntimeConfig:
    model_root: str
    weights_file: str
    config_file: str
    tokenizer_file: str | None = None

def validate_local_runtime(config: LocalRuntimeConfig) -> dict:
    root = Path(config.model_root).resolve()
    if not root.is_dir():
        raise ValueError("Diretório do modelo local não existe.")
    paths = {}
    for label, relative in (("weights", config.weights_file), ("config", config.config_file),
                            ("tokenizer", config.tokenizer_file)):
        if relative is None:
            continue
        candidate = (root / relative).resolve()
        if root not in candidate.parents:
            raise ValueError("Arquivo do modelo fora do diretório autorizado.")
        if not candidate.is_file() or candidate.stat().st_size == 0:
            raise ValueError(f"Artefato local ausente ou vazio: {label}.")
        paths[label] = str(candidate)
    if "weights" not in paths or "config" not in paths:
        raise ValueError("Pesos e configuração do modelo são obrigatórios.")
    return {"ready": True, "runtime": "self_hosted_local", "artifacts": paths}
