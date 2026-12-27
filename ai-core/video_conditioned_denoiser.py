"""First-party video denoiser with learned global conditioning injection."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class VideoConditionedDenoiser(nn.Module):
  def __init__(self,latent_channels=32,condition_dim=256,hidden_channels=64):
   super().__init__()
   if latent_channels<1 or condition_dim<1 or hidden_channels<8 or hidden_channels%8: raise ValueError("dimensões inválidas.")
   self.input=nn.Conv3d(latent_channels,hidden_channels,3,padding=1)
   self.condition=nn.Sequential(nn.Linear(condition_dim,hidden_channels*2),nn.SiLU(),nn.Linear(hidden_channels*2,hidden_channels*2))
   self.blocks=nn.Sequential(nn.GroupNorm(8,hidden_channels),nn.SiLU(),nn.Conv3d(hidden_channels,hidden_channels,3,padding=1),nn.GroupNorm(8,hidden_channels),nn.SiLU(),nn.Conv3d(hidden_channels,hidden_channels,3,padding=1))
   self.output=nn.Conv3d(hidden_channels,latent_channels,3,padding=1)
   self.latent_channels=latent_channels; self.condition_dim=condition_dim
  def forward(self,noisy_latent,condition):
   if noisy_latent.ndim!=5 or noisy_latent.shape[1]!=self.latent_channels: raise ValueError("latente precisa ser [B,C,T,H,W].")
   if condition.ndim!=2 or condition.shape!=(noisy_latent.shape[0],self.condition_dim): raise ValueError("condition precisa ser [B,condition_dim].")
   h=self.input(noisy_latent); scale,shift=self.condition(condition).chunk(2,dim=1)
   h=h*(1+scale[:,:,None,None,None])+shift[:,:,None,None,None]
   h=h+self.blocks(h)
   return self.output(h)
def build_video_conditioned_denoiser(latent_channels=32,condition_dim=256,hidden_channels=64):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return VideoConditionedDenoiser(latent_channels,condition_dim,hidden_channels)
