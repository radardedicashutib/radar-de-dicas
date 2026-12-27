"""First-party reference-image encoder; random initialization, research prototype only."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class ReferenceImageEncoder(nn.Module):
  def __init__(self, embedding_dim=128, base_channels=32):
   super().__init__()
   if embedding_dim<8 or base_channels<8: raise ValueError("dimensões precisam ser >= 8.")
   self.features=nn.Sequential(nn.Conv2d(3,base_channels,5,stride=2,padding=2),nn.SiLU(),nn.Conv2d(base_channels,base_channels*2,3,stride=2,padding=1),nn.GroupNorm(8,base_channels*2),nn.SiLU(),nn.Conv2d(base_channels*2,base_channels*4,3,stride=2,padding=1),nn.GroupNorm(8,base_channels*4),nn.SiLU(),nn.AdaptiveAvgPool2d(1),nn.Flatten())
   self.projection=nn.Linear(base_channels*4,embedding_dim)
  def forward(self,image):
   if image.ndim!=4 or image.shape[1]!=3: raise ValueError("imagem precisa ser [B,3,H,W].")
   if not torch.is_floating_point(image) or not bool(torch.isfinite(image).all()): raise ValueError("imagem precisa ser float finita.")
   if bool((image<0).any()) or bool((image>1).any()): raise ValueError("imagem precisa estar em [0,1].")
   return self.projection(self.features(image))
def build_reference_image_encoder(embedding_dim=128,base_channels=32):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return ReferenceImageEncoder(embedding_dim,base_channels)
