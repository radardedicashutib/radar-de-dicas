"""Fuse trainable text and product-image encoders into one denoiser condition."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError: torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class VideoConditioningEncoder(nn.Module):
  def __init__(self,text_dim=128,image_dim=128,condition_dim=256):
   super().__init__()
   if min(text_dim,image_dim,condition_dim)<8: raise ValueError("dimensões inválidas.")
   self.text=nn.Linear(text_dim,condition_dim); self.image=nn.Linear(image_dim,condition_dim)
   self.mix=nn.Sequential(nn.Linear(condition_dim*2,condition_dim),nn.SiLU(),nn.Linear(condition_dim,condition_dim))
  def forward(self,text_vector,image_vector):
   if text_vector.ndim!=2 or image_vector.ndim!=2 or text_vector.shape[0]!=image_vector.shape[0]: raise ValueError("vetores precisam ser [B,D] e alinhados.")
   return self.mix(torch.cat((self.text(text_vector),self.image(image_vector)),dim=-1))
def build_video_conditioning_encoder(text_dim=128,image_dim=128,condition_dim=256):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return VideoConditioningEncoder(text_dim,image_dim,condition_dim)
