"""Numerical sanity gates for generated latent video before decoding/export."""
from __future__ import annotations
import math
def assess_latent_video(latent,*,max_abs_value=100.0):
 shape=getattr(latent,"shape",None)
 if shape is None or len(shape)!=5: raise ValueError("latente precisa ter shape [B,C,T,H,W].")
 if any(int(v)<1 for v in shape): raise ValueError("dimensões vazias.")
 if hasattr(latent,"detach"):
  import torch
  finite=bool(torch.isfinite(latent).all()); peak=float(latent.detach().abs().max().cpu())
  mean=float(latent.detach().mean().cpu()); std=float(latent.detach().std(unbiased=False).cpu())
 else:
  values=[float(v) for v in latent]
  finite=all(math.isfinite(v) for v in values); peak=max((abs(v) for v in values),default=0); mean=sum(values)/max(1,len(values)); std=math.sqrt(sum((v-mean)**2 for v in values)/max(1,len(values)))
 return {"valid":finite and peak<=max_abs_value,"shape":list(shape),"peak_abs":peak,"mean":mean,"std":std,"reason":None if finite and peak<=max_abs_value else "non-finite-or-exploding-latent"}
