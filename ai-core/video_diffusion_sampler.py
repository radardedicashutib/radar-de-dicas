"""Deterministic DDIM-style sampler for a trained first-party video denoiser."""
from __future__ import annotations
try: import torch
except ImportError: torch=None
class NeuralDependencyMissing(RuntimeError): pass
@torch.no_grad() if torch is not None else (lambda f:f)
def sample_video_latent(model,condition,shape,alpha_bars,*,steps=30,seed=42,device="cpu"):
 if torch is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 if len(shape)!=5 or shape[0]!=condition.shape[0] or steps<2: raise ValueError("shape ou steps inválidos.")
 if alpha_bars.ndim!=1 or alpha_bars.numel()<2: raise ValueError("alpha_bars inválido.")
 if not bool(torch.isfinite(alpha_bars).all()) or bool((alpha_bars<=0).any()) or bool((alpha_bars>1).any()): raise ValueError("alpha_bars deve conter valores finitos em (0,1].")
 generator=torch.Generator(device=device).manual_seed(seed)
 x=torch.randn(shape,generator=generator,device=device)
 schedule=torch.linspace(alpha_bars.numel()-1,0,steps,device=device).long().unique_consecutive()
 for i,t in enumerate(schedule):
  ts=torch.full((shape[0],),int(t.item()),device=device,dtype=torch.long)
  eps=model(x,condition,ts)
  if eps.shape!=x.shape: raise ValueError("denoiser retornou shape incompatível.")
  at=alpha_bars[t].to(device=device,dtype=x.dtype)
  clean=(x-(1-at).clamp_min(0).sqrt()*eps)/at.clamp_min(1e-8).sqrt()
  if i+1==len(schedule): x=clean
  else:
   prev=alpha_bars[schedule[i+1]].to(device=device,dtype=x.dtype)
   x=prev.sqrt()*clean+(1-prev).clamp_min(0).sqrt()*eps
 return x
