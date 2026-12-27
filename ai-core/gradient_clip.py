"""Optional tensor gradient clipping helper with explicit dependency failure."""
from __future__ import annotations
try: import torch
except ImportError: torch=None
class NeuralDependencyMissing(RuntimeError): pass
def clip_gradients(parameters,max_norm:float):
 if torch is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 if max_norm<=0: raise ValueError("max_norm precisa ser positivo.")
 params=list(parameters)
 if not params: raise ValueError("lista de parâmetros vazia.")
 return float(torch.nn.utils.clip_grad_norm_(params,max_norm))
