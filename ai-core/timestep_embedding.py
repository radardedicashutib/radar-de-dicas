"""Sinusoidal diffusion timestep embeddings (standard-library helper)."""
from __future__ import annotations
import math

def sinusoidal_embedding(timestep: int, dimension: int, *, max_period: float = 10000.0) -> tuple[float,...]:
    if not isinstance(timestep,int) or isinstance(timestep,bool) or timestep < 0:
        raise ValueError("timestep inválido.")
    if not isinstance(dimension,int) or isinstance(dimension,bool) or dimension < 2:
        raise ValueError("dimension precisa ser >= 2.")
    half=dimension//2
    values=[]
    for i in range(half):
        frequency=math.exp(-math.log(max_period)*i/max(1,half))
        values.extend((math.sin(timestep*frequency),math.cos(timestep*frequency)))
    result=values[:dimension]
    if len(result)<dimension: result.append(0.0)
    return tuple(result)
