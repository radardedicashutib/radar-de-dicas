"""Small reproducible training configuration contract."""
from __future__ import annotations
from dataclasses import dataclass
@dataclass(frozen=True)
class TrainingConfig:
 learning_rate:float
 batch_size:int
 epochs:int
 seed:int
 gradient_clip_norm:float=1.0
def validate_training_config(c):
 if not isinstance(c,TrainingConfig): raise TypeError("configuração inválida.")
 if not 0<c.learning_rate<=1 or c.batch_size<1 or c.epochs<1 or c.gradient_clip_norm<=0: raise ValueError("hiperparâmetros inválidos.")
 if isinstance(c.seed,bool) or not 0<=c.seed<=2**32-1: raise ValueError("seed inválida.")
 return c
