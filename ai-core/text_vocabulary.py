"""Versionable vocabulary builder for first-party text-model experiments."""
from __future__ import annotations
from collections import Counter
def build_vocabulary(texts, *, min_frequency: int = 1, max_tokens: int = 10000):
    if min_frequency < 1 or max_tokens < 3: raise ValueError("limites inválidos.")
    counts=Counter()
    for text in texts:
        if not isinstance(text,str): raise TypeError("cada texto precisa ser string.")
        counts.update(text.split())
    ranked=sorted((t for t,c in counts.items() if c>=min_frequency),key=lambda t:(-counts[t],t))
    tokens=["<pad>","<unk>","<bos>"]+ranked[:max_tokens-3]
    return {"schema_version":1,"tokens":tokens,"counts":{t:counts[t] for t in tokens[3:]}}
def validate_vocabulary(vocab):
    if not isinstance(vocab,dict) or vocab.get("schema_version")!=1: raise ValueError("vocabulário inválido.")
    ts=vocab.get("tokens")
    if not isinstance(ts,list) or ts[:3]!=["<pad>","<unk>","<bos>"] or len(ts)!=len(set(ts)): raise ValueError("tokens inválidos.")
    return vocab
