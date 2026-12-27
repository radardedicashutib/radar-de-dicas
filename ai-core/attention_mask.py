"""Create boolean padding masks for token attention."""
from __future__ import annotations
def token_attention_mask(token_ids, pad_id: int=0):
    if not token_ids: raise ValueError("sequência vazia.")
    if any(isinstance(x,bool) or not isinstance(x,int) or x<0 for x in token_ids): raise ValueError("IDs inválidos.")
    return [x!=pad_id for x in token_ids]
