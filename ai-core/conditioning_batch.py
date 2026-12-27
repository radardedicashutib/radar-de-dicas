"""Batch alignment checks for prompt and product-reference conditions."""
from __future__ import annotations
def validate_condition_batch(prompts, image_hashes):
    if not isinstance(prompts,(list,tuple)) or not isinstance(image_hashes,(list,tuple)): raise TypeError("lotes precisam ser listas.")
    if not prompts or len(prompts)!=len(image_hashes): raise ValueError("lotes vazios ou tamanhos diferentes.")
    if any(not isinstance(p,str) or not p.strip() for p in prompts): raise ValueError("prompt vazio.")
    if any(not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h) for h in image_hashes): raise ValueError("hash de referência inválido.")
    return len(prompts)
