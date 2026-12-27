"""Compute finite scalar statistics for latent calibration reports."""
from __future__ import annotations
import math
def summarize_latents(values):
 xs=[float(x) for x in values]
 if not xs: raise ValueError("latentes vazios.")
 if any(not math.isfinite(x) for x in xs): raise ValueError("latente não finito.")
 mean=sum(xs)/len(xs)
 variance=sum((x-mean)**2 for x in xs)/len(xs)
 return {"count":len(xs),"mean":mean,"std":math.sqrt(variance),"min":min(xs),"max":max(xs)}
