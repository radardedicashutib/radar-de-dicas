"""Shape-safe fusion of already-computed conditioning vectors."""
from __future__ import annotations
def fuse_condition_vectors(text_vector, image_vector, *, text_weight:float=0.5):
    if not 0<=text_weight<=1: raise ValueError("text_weight deve estar entre 0 e 1.")
    if len(text_vector)!=len(image_vector) or not text_vector: raise ValueError("vetores precisam ter mesmo tamanho não nulo.")
    a=[]; b=[]
    for x,y in zip(text_vector,image_vector):
        x=float(x); y=float(y)
        if not __import__("math").isfinite(x) or not __import__("math").isfinite(y): raise ValueError("vetores devem ser finitos.")
        a.append(text_weight*x+(1-text_weight)*y); b.append(x-y)
    return {"fused":a,"difference":b}
