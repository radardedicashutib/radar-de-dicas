"""Deterministic uniform frame-index sampler for clip preparation."""
from __future__ import annotations
def sample_frame_indices(total_frames:int, count:int):
    if total_frames<1 or count<1: raise ValueError("quantidades precisam ser positivas.")
    if count>total_frames: raise ValueError("não é possível amostrar mais quadros que o total.")
    if count==1: return [0]
    return [round(i*(total_frames-1)/(count-1)) for i in range(count)]
