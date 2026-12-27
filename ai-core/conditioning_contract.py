"""Validated conditioning payload contract for future image/text-conditioned diffusion."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib

@dataclass(frozen=True)
class DiffusionConditioning:
    prompt: str
    reference_sha256: str
    guidance_scale: float = 1.0
    negative_prompt: str = ""

def validate_conditioning(value: DiffusionConditioning) -> DiffusionConditioning:
    if not isinstance(value,DiffusionConditioning): raise TypeError("conditioning inválido.")
    if not value.prompt.strip(): raise ValueError("prompt obrigatório.")
    digest=value.reference_sha256.lower()
    if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("SHA-256 da imagem de referência inválido.")
    if not 0.0 <= value.guidance_scale <= 20.0: raise ValueError("guidance_scale fora do limite.")
    if not isinstance(value.negative_prompt,str): raise ValueError("negative_prompt inválido.")
    return value
