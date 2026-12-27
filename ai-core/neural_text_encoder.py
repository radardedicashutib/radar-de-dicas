"""Trainable first-party text encoder using only project-initialized embeddings."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError: torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class NeuralTextEncoder(nn.Module):
  def __init__(self,vocab_size,dim=128,max_length=128):
   super().__init__()
   if vocab_size<4 or dim<8 or max_length<2: raise ValueError("configuração inválida.")
   self.embedding=nn.Embedding(vocab_size,dim,padding_idx=0)
   self.position=nn.Parameter(torch.zeros(1,max_length,dim))
   layer=nn.TransformerEncoderLayer(d_model=dim,nhead=4,dim_feedforward=dim*4,batch_first=True,norm_first=True)
   self.encoder=nn.TransformerEncoder(layer,num_layers=2)
   self.max_length=max_length; self.dim=dim
  def forward(self,token_ids):
   if token_ids.ndim!=2 or token_ids.shape[1]>self.max_length: raise ValueError("token_ids precisa ser [B,L] dentro do limite.")
   mask=token_ids.eq(0)
   x=self.embedding(token_ids)+self.position[:,:token_ids.shape[1]]
   x=self.encoder(x,src_key_padding_mask=mask)
   valid=(~mask).unsqueeze(-1)
   return (x*valid).sum(1)/valid.sum(1).clamp_min(1)
def build_text_encoder(vocab_size,dim=128,max_length=128):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return NeuralTextEncoder(vocab_size,dim,max_length)
