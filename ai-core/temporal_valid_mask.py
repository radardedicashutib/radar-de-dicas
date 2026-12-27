"""Build temporal validity masks for padded frame sequences."""
from __future__ import annotations
def build_temporal_mask(lengths, max_frames: int):
    if max_frames<1 or not lengths: raise ValueError("dimensões inválidas.")
    if any(isinstance(n,bool) or not isinstance(n,int) or n<1 or n>max_frames for n in lengths): raise ValueError("comprimento inválido.")
    return [[i<n for i in range(max_frames)] for n in lengths]
