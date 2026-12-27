"""Derive deterministic independent seeds for named experiment stages."""
from __future__ import annotations
import hashlib
def derive_seed(base_seed:int,stage:str):
 if isinstance(base_seed,bool) or not isinstance(base_seed,int) or not 0<=base_seed<=2**32-1 or not stage.strip(): raise ValueError("seed/etapa inválidos.")
 raw=f"{base_seed}:{stage}".encode()
 return int.from_bytes(hashlib.sha256(raw).digest()[:4],"big")
