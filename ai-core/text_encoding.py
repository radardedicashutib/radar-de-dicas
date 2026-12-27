"""Encode token sequences with a validated vocabulary; no learned semantics."""
from __future__ import annotations
from text_vocabulary import validate_vocabulary
def encode_tokens(tokens, vocabulary, *, max_length: int = 128, add_bos: bool = True):
    validate_vocabulary(vocabulary)
    if max_length<1: raise ValueError("max_length precisa ser positivo.")
    if any(not isinstance(t,str) for t in tokens): raise TypeError("tokens inválidos.")
    ids={t:i for i,t in enumerate(vocabulary["tokens"])}
    seq=([2] if add_bos else [])+[ids.get(t,1) for t in tokens]
    seq=seq[:max_length]
    return seq+[0]*(max_length-len(seq))
