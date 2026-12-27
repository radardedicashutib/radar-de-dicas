"""Optional trainable token embedding table; initialized from scratch."""
from __future__ import annotations
try:
 import torch
 from torch import nn
except ImportError:
 torch=None; nn=None
class NeuralDependencyMissing(RuntimeError): pass
if nn is not None:
 class TokenEmbedding(nn.Module):
  def __init__(self,vocab_size:int,embedding_dim:int,padding_idx:int=0):
   super().__init__()
   if vocab_size<3 or embedding_dim<8 or not 0<=padding_idx<vocab_size: raise ValueError("dimensões inválidas.")
   self.table=nn.Embedding(vocab_size,embedding_dim,padding_idx=padding_idx)
  def forward(self,token_ids):
   if token_ids.dtype not in (torch.int32,torch.int64) or token_ids.ndim!=2: raise ValueError("token_ids precisa ser [B,L] inteiro.")
   return self.table(token_ids.long())
def build_token_embedding(vocab_size:int,embedding_dim:int,padding_idx:int=0):
 if nn is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 return TokenEmbedding(vocab_size,embedding_dim,padding_idx)
