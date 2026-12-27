"""Classifier-free guidance combination for predicted noise vectors."""
from __future__ import annotations
def apply_guidance(unconditional, conditional, scale: float):
    if len(unconditional)!=len(conditional) or not unconditional: raise ValueError("previsões incompatíveis.")
    if not 0<=scale<=30: raise ValueError("scale fora do intervalo.")
    out=[]
    for u,c in zip(unconditional,conditional):
        u=float(u); c=float(c)
        if not __import__("math").isfinite(u) or not __import__("math").isfinite(c): raise ValueError("previsão não finita.")
        out.append(u+scale*(c-u))
    return out
