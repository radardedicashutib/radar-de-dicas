"""Masked mean pooling for token feature vectors."""
from __future__ import annotations
def masked_mean_pool(vectors,mask):
 if len(vectors)!=len(mask) or not vectors: raise ValueError("sequência/máscara incompatíveis.")
 width=len(vectors[0])
 if width<1 or any(len(v)!=width for v in vectors): raise ValueError("vetores com dimensões inconsistentes.")
 chosen=[v for v,m in zip(vectors,mask) if m]
 if not chosen: raise ValueError("máscara não selecionou tokens.")
 return [sum(float(v[i]) for v in chosen)/len(chosen) for i in range(width)]
