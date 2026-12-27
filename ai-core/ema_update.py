"""Numerically safe exponential moving average update for parameter lists."""
from __future__ import annotations
def ema_update(shadow, current, decay:float):
 if len(shadow)!=len(current) or not shadow: raise ValueError("parâmetros incompatíveis.")
 if not 0<=decay<1: raise ValueError("decay deve estar em [0,1).")
 out=[]
 for s,c in zip(shadow,current):
  s=float(s); c=float(c)
  if not __import__("math").isfinite(s) or not __import__("math").isfinite(c): raise ValueError("parâmetro não finito.")
  out.append(decay*s+(1-decay)*c)
 return out
