"""Normalize finite RGB values to [0,1] without mutating input."""
from __future__ import annotations
def normalize_rgb(values, *, source_max: float=255.0):
    if source_max<=0: raise ValueError("source_max precisa ser positivo.")
    out=[]
    for v in values:
        x=float(v)
        if x<0 or x>source_max: raise ValueError("pixel fora do intervalo.")
        out.append(x/source_max)
    return out
