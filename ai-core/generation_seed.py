"""Reproducible seed contract for generation and training experiments."""
from __future__ import annotations
def validate_seed(seed):
    if isinstance(seed,bool) or not isinstance(seed,int) or not 0<=seed<=2**32-1: raise ValueError("seed precisa ser inteiro entre 0 e 2^32-1.")
    return seed
