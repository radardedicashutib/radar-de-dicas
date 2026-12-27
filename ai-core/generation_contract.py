"""Strict contract for a future latent video generation request."""
from __future__ import annotations
from dataclasses import dataclass
@dataclass(frozen=True)
class LatentVideoRequest:
 width:int
 height:int
 frames:int
 fps:int
 seed:int
 reference_sha256:str
 prompt:str
def validate_generation_request(r):
 if not isinstance(r,LatentVideoRequest): raise TypeError("Pedido inválido.")
 if r.width<64 or r.height<64 or r.width*9!=r.height*16: raise ValueError("Formato precisa ser vertical 9:16.")
 if not 2<=r.frames<=96: raise ValueError("Quantidade de quadros fora do limite.")
 if not 1<=r.fps<=30: raise ValueError("FPS fora do limite.")
 if not isinstance(r.seed,int) or isinstance(r.seed,bool) or r.seed<0: raise ValueError("Seed inválida.")
 if len(r.reference_sha256)!=64 or any(c not in "0123456789abcdef" for c in r.reference_sha256.lower()): raise ValueError("Hash de referência inválido.")
 if not r.prompt.strip(): raise ValueError("Prompt obrigatório.")
 return r
