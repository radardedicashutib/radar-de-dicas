"""Explicit latent scaling contract for diffusion experiments."""
from __future__ import annotations
def scale_latents(values, factor: float):
    if factor<=0: raise ValueError("factor precisa ser positivo.")
    out=[]
    for v in values:
        x=float(v)
        if not __import__("math").isfinite(x): raise ValueError("latente não finito.")
        out.append(x*factor)
    return out
def unscale_latents(values, factor: float):
    if factor<=0: raise ValueError("factor precisa ser positivo.")
    return scale_latents(values,1.0/factor)
