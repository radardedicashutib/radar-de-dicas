"""Inference request settings for local model execution."""
from __future__ import annotations
from dataclasses import dataclass
@dataclass(frozen=True)
class InferenceConfig:
 steps:int=30
 guidance_scale:float=1.0
 seed:int=0
 def validate(self):
  if not 1<=self.steps<=2000: raise ValueError("steps fora do intervalo.")
  if not 0<=self.guidance_scale<=30: raise ValueError("guidance_scale fora do intervalo.")
  if isinstance(self.seed,bool) or not 0<=self.seed<=2**32-1: raise ValueError("seed inválida.")
  return self
