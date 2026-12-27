"""Optional PyTorch temporal self-attention for latent video tensors."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class TemporalSelfAttention(nn.Module):
  def __init__(self,channels:int,heads:int=4):
   super().__init__()
   if channels<4 or heads<1 or channels%heads: raise ValueError("channels precisa ser divisível por heads.")
   self.norm=nn.LayerNorm(channels); self.attn=nn.MultiheadAttention(channels,heads,batch_first=True)
  def forward(self,x):
   if x.ndim!=5: raise ValueError("x precisa ter formato [B,C,T,H,W].")
   b,c,t,h,w=x.shape
   seq=x.permute(0,3,4,2,1).reshape(b*h*w,t,c)
   seq=self.norm(seq); out,_=self.attn(seq,seq,seq,need_weights=False)
   return x + out.reshape(b,h,w,t,c).permute(0,4,3,1,2)
def build_temporal_attention(channels:int,heads:int=4):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return TemporalSelfAttention(channels,heads)
