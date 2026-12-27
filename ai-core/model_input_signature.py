"""Stable input signature for a model experiment."""
from __future__ import annotations
import hashlib,json
def input_signature(*,clip_shape,token_length,reference_channels=3):
 if len(clip_shape)!=5 or any(int(x)<1 for x in clip_shape) or token_length<1 or reference_channels!=3: raise ValueError("assinatura de entrada inválida.")
 payload={"clip_shape":[int(x) for x in clip_shape],"token_length":int(token_length),"reference_channels":reference_channels}
 canonical=json.dumps(payload,sort_keys=True,separators=(",",":"))
 return {"schema_version":1,"payload":payload,"sha256":hashlib.sha256(canonical.encode()).hexdigest()}
