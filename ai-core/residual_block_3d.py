"""Optional residual 3D convolution block for latent video features."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class ResidualBlock3D(nn.Module):
  def __init__(self,channels:int):
   super().__init__()
   if channels<8 or channels%8: raise ValueError("channels precisa ser múltiplo de 8 e >= 8.")
   self.net=nn.Sequential(nn.GroupNorm(8,channels),nn.SiLU(),nn.Conv3d(channels,channels,3,padding=1),nn.GroupNorm(8,channels),nn.SiLU(),nn.Conv3d(channels,channels,3,padding=1))
  def forward(self,x):
   if x.ndim!=5: raise ValueError("x precisa ter formato [B,C,T,H,W].")
   return x+self.net(x)
def build_residual_block_3d(channels:int):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return ResidualBlock3D(channels)
