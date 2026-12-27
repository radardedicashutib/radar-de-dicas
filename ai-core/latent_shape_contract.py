"""Validate latent video tensor dimensions independent of framework."""
from __future__ import annotations
def validate_latent_shape(shape,channels:int):
 if len(shape)!=5 or channels<1: raise ValueError("shape precisa ser [B,C,T,H,W].")
 b,c,t,h,w=shape
 if min(b,c,t,h,w)<1 or c!=channels: raise ValueError("dimensões latentes inválidas.")
 return tuple(shape)
