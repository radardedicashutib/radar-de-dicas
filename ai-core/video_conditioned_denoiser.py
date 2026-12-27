"""First-party video denoiser with explicit diffusion-timestep conditioning."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 from temporal_attention import TemporalSelfAttention
 class VideoConditionedDenoiser(nn.Module):
  def __init__(self,latent_channels=64,condition_dim=256,hidden_channels=64):
   super().__init__()
   if latent_channels<1 or condition_dim<1 or hidden_channels<8 or hidden_channels%8: raise ValueError("dimensões inválidas.")
   self.input=nn.Conv3d(latent_channels,hidden_channels,3,padding=1)
   self.condition=nn.Sequential(nn.Linear(condition_dim,hidden_channels*2),nn.SiLU(),nn.Linear(hidden_channels*2,hidden_channels*2))
   self.time=nn.Sequential(nn.Linear(hidden_channels,hidden_channels*2),nn.SiLU(),nn.Linear(hidden_channels*2,hidden_channels*2))
   self.time_dim=hidden_channels
   self.blocks=nn.Sequential(nn.GroupNorm(8,hidden_channels),nn.SiLU(),nn.Conv3d(hidden_channels,hidden_channels,3,padding=1),nn.GroupNorm(8,hidden_channels),nn.SiLU(),nn.Conv3d(hidden_channels,hidden_channels,3,padding=1))
   self.temporal=TemporalSelfAttention(hidden_channels,heads=8)
   self.output=nn.Conv3d(hidden_channels,latent_channels,3,padding=1)
   self.latent_channels=latent_channels; self.condition_dim=condition_dim
  def forward(self,noisy_latent,condition,timesteps=None):
   if noisy_latent.ndim!=5 or noisy_latent.shape[1]!=self.latent_channels: raise ValueError("latente precisa ser [B,C,T,H,W].")
   if condition.ndim!=2 or condition.shape!=(noisy_latent.shape[0],self.condition_dim): raise ValueError("condition precisa ser [B,condition_dim].")
   if not bool(torch.isfinite(noisy_latent).all()) or not bool(torch.isfinite(condition).all()): raise ValueError("latente/condição contém NaN ou infinito.")
   if noisy_latent.device!=condition.device or noisy_latent.device!=next(self.parameters()).device: raise ValueError("latente, condição e modelo precisam estar no mesmo dispositivo.")
   if timesteps is None: raise ValueError("timesteps é obrigatório para difusão.")
   if timesteps.ndim!=1 or timesteps.shape[0]!=noisy_latent.shape[0] or timesteps.dtype not in (torch.int32,torch.int64) or bool((timesteps<0).any()): raise ValueError("timesteps precisa ser vetor inteiro [B] não negativo.")
   half=self.time_dim//2
   freq=torch.exp(torch.arange(half,device=noisy_latent.device,dtype=torch.float32)*(-__import__("math").log(10000.0)/max(1,half-1)))
   phase=timesteps.to(device=noisy_latent.device,dtype=torch.float32)[:,None]*freq[None,:]
   emb=torch.cat((phase.sin(),phase.cos()),dim=1)
   if emb.shape[1]<self.time_dim: emb=torch.nn.functional.pad(emb,(0,self.time_dim-emb.shape[1]))
   scale,shift=self.condition(condition).chunk(2,dim=1)
   ts,th=self.time(emb.to(dtype=condition.dtype)).chunk(2,dim=1)
   scale=scale+ts; shift=shift+th
   h=self.input(noisy_latent); h=h*(1+scale[:,:,None,None,None])+shift[:,:,None,None,None]
   h=h+self.blocks(h)
   h=self.temporal(h)
   return self.output(h)
def build_video_conditioned_denoiser(latent_channels=64,condition_dim=256,hidden_channels=64):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return VideoConditionedDenoiser(latent_channels,condition_dim,hidden_channels)
