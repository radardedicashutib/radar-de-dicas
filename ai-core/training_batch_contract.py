"""Validate aligned training batches without loading tensor frameworks."""
from __future__ import annotations
def validate_training_batch(*,clips,token_ids,reference_hashes):
 n=len(clips)
 if n<1 or len(token_ids)!=n or len(reference_hashes)!=n: raise ValueError("lotes precisam ter mesmo tamanho não nulo.")
 if any(not isinstance(row,(list,tuple)) or not row for row in token_ids): raise ValueError("tokens inválidos.")
 if any(any(isinstance(t,bool) or not isinstance(t,int) or t<0 for t in row) for row in token_ids): raise ValueError("IDs de token inválidos.")
 if any(not isinstance(h,str) or len(h)!=64 or any(c not in "0123456789abcdef" for c in h) for h in reference_hashes): raise ValueError("hash inválido.")
 return {"batch_size":n,"sequence_lengths":[len(row) for row in token_ids]}
