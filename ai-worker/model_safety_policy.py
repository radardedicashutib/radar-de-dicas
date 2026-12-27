"""Fail-closed policy for model artifacts and inference execution."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ModelSafetyPolicy:
    allow_network: bool = False
    allow_remote_code: bool = False
    allow_auto_download: bool = False
    require_checkpoint_hashes: bool = True
    max_prompt_chars: int = 2400

def validate_model_safety(policy: ModelSafetyPolicy) -> dict:
    if policy.allow_network or policy.allow_remote_code or policy.allow_auto_download:
        raise ValueError("O motor próprio não permite rede, código remoto ou download automático.")
    if not policy.require_checkpoint_hashes:
        raise ValueError("A verificação de integridade dos pesos é obrigatória.")
    if not 1<=policy.max_prompt_chars<=2400:
        raise ValueError("Limite de prompt inválido.")
    return {"network":False,"remote_code":False,"auto_download":False,
            "checkpoint_hashes_required":True}
