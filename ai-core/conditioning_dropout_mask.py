"""Build per-sample classifier-free conditioning dropout masks."""
from __future__ import annotations
def build_dropout_mask(random_values, probability:float):
 if not 0<=probability<=1 or not random_values: raise ValueError("probabilidade ou lote inválido.")
 if any(not 0<=float(x)<1 for x in random_values): raise ValueError("valores precisam estar em [0,1).")
 return [float(x)<probability for x in random_values]
