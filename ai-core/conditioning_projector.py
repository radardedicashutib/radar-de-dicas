"""First-party learned projection for already encoded conditioning vectors."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class ConditioningProjector(nn.Module):
  def __init__(self,input_dim:int,output_dim:int):
   super().__init__()
   if input_dim<1 or output_dim<1: raise ValueError("dimensões inválidas.")
   self.net=nn.Sequential(nn.Linear(input_dim,output_dim),nn.SiLU(),nn.Linear(output_dim,output_dim))
  def forward(self,x):
   if x.ndim!=2: raise ValueError("entrada precisa ser [B,D].")
   return self.net(x)
def build_projector(input_dim:int,output_dim:int):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return ConditioningProjector(input_dim,output_dim)
