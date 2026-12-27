"""Optional learned cross-attention over query and condition sequences."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class CrossAttention(nn.Module):
  def __init__(self,dim:int,heads:int=4):
   super().__init__()
   if dim<1 or heads<1 or dim%heads: raise ValueError("dim precisa ser divisível por heads.")
   self.attn=nn.MultiheadAttention(dim,heads,batch_first=True)
  def forward(self,query,condition,key_padding_mask=None):
   if query.ndim!=3 or condition.ndim!=3 or query.shape[0]!=condition.shape[0] or query.shape[2]!=condition.shape[2]: raise ValueError("tensores precisam ser [B,L,D] compatíveis.")
   return self.attn(query,condition,condition,key_padding_mask=key_padding_mask,need_weights=False)[0]
def build_cross_attention(dim:int,heads:int=4):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return CrossAttention(dim,heads)
