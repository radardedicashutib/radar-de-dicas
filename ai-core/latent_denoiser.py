"""Small optional 3D latent denoiser prototype; not a trained generator."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
if torch is not None:\n from residual_block_3d import ResidualBlock3D
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class LatentDenoiser3D(nn.Module):
  def __init__(self,latent_channels:int=32,hidden_channels:int=64):
   super().__init__()
   if latent_channels<1 or hidden_channels<8 or hidden_channels%8: raise ValueError("Canais inválidos.")
   self.input=nn.Conv3d(latent_channels,hidden_channels,3,padding=1)
   self.block1=ResidualBlock3D(hidden_channels); self.block2=ResidualBlock3D(hidden_channels)
   self.output=nn.Sequential(nn.GroupNorm(8,hidden_channels),nn.SiLU(),nn.Conv3d(hidden_channels,latent_channels,3,padding=1))
  def forward(self,latent):
   if latent.ndim!=5: raise ValueError("latent precisa ser [B,C,T,H,W].")
   x=self.input(latent); x=self.block2(self.block1(x)); return self.output(x)
def build_latent_denoiser(latent_channels:int=32,hidden_channels:int=64):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return LatentDenoiser3D(latent_channels,hidden_channels)
