"""Validate per-timestep loss weights for diffusion objectives."""
from __future__ import annotations
import math
def validate_loss_weights(weights,steps:int):
 if steps<1 or len(weights)!=steps: raise ValueError("quantidade de pesos inválida.")
 out=[float(x) for x in weights]
 if any(not math.isfinite(x) or x<=0 for x in out): raise ValueError("pesos devem ser positivos e finitos.")
 return out
