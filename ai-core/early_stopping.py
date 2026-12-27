"""Stateful early-stopping tracker for validation loss."""
from __future__ import annotations
class EarlyStopping:
 def __init__(self,patience:int,min_delta:float=0.0):
  if patience<1 or min_delta<0: raise ValueError("parâmetros inválidos.")
  self.patience=patience; self.min_delta=min_delta; self.best=None; self.bad_epochs=0
 def update(self,metric:float):
  import math
  x=float(metric)
  if not math.isfinite(x): raise ValueError("métrica não finita.")
  improved=self.best is None or x<self.best-self.min_delta
  if improved: self.best=x; self.bad_epochs=0
  else: self.bad_epochs+=1
  return {"improved":improved,"stop":self.bad_epochs>=self.patience,"best":self.best}
