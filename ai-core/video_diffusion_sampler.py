"""Deterministic DDIM-style sampler for a trained first-party video denoiser."""
from __future__ import annotations
try: import torch
except ImportError: torch=None
class NeuralDependencyMissing(RuntimeError): pass
@torch.no_grad() if torch is not None else (lambda f:f)
def sample_video_latent(model,condition,shape,alpha_bars,*,steps=30,seed=42,device="cpu"):
 if torch is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 if device not in ("cpu","cuda"): raise ValueError("device precisa ser cpu ou cuda.")
 if device=="cuda" and not torch.cuda.is_available(): raise NeuralDependencyMissing("CUDA não está disponível.")
 if not isinstance(condition,torch.Tensor) or condition.ndim!=2: raise ValueError("condition precisa ser tensor [B,D].")
 if len(shape)!=5 or any(not isinstance(v,int) or isinstance(v,bool) or v<1 for v in shape) or shape[0]!=condition.shape[0]: raise ValueError("shape inválido ou incompatível com condition.")
 if not bool(torch.isfinite(condition).all()): raise ValueError("condition contém NaN ou infinito.")
 if not isinstance(steps,int) or isinstance(steps,bool) or steps<2: raise ValueError("steps precisa ser inteiro >= 2.")
 if not isinstance(seed,int) or isinstance(seed,bool) or seed<0: raise ValueError("seed precisa ser inteiro não negativo.")
 if alpha_bars.ndim!=1 or alpha_bars.numel()<2: raise ValueError("alpha_bars inválido.")
 alpha_bars=alpha_bars.to(device=device)
 if not bool(torch.isfinite(alpha_bars).all()) or bool((alpha_bars<=0).any()) or bool((alpha_bars>1).any()): raise ValueError("alpha_bars deve conter valores finitos em (0,1].")
 expected_channels=getattr(model,"latent_channels",None)
 if expected_channels is not None and shape[1]!=expected_channels: raise ValueError("shape incompatível com latent_channels do denoiser.")
 expected_condition_dim=getattr(model,"condition_dim",None)
 if expected_condition_dim is not None and condition.shape[1]!=expected_condition_dim: raise ValueError("condition incompatível com condition_dim do denoiser.")
 condition=condition.to(device=device,dtype=torch.float32)
 generator=torch.Generator(device=device).manual_seed(seed)
 x=torch.randn(shape,generator=generator,device=device)
 schedule=torch.linspace(alpha_bars.numel()-1,0,min(steps,alpha_bars.numel()),device=device).long().unique_consecutive()
 for i,t in enumerate(schedule):
  ts=torch.full((shape[0],),int(t.item()),device=device,dtype=torch.long)
  eps=model(x,condition,ts)
  if not isinstance(eps,torch.Tensor) or eps.shape!=x.shape: raise ValueError("denoiser retornou tensor com shape incompatível.")
  if not bool(torch.isfinite(eps).all()): raise RuntimeError("denoiser retornou valores não finitos.")
  at=alpha_bars[t].to(device=device,dtype=x.dtype)
  clean=(x-(1-at).clamp_min(0).sqrt()*eps)/at.clamp_min(1e-8).sqrt()
  if i+1==len(schedule): x=clean
  else:
   prev=alpha_bars[schedule[i+1]].to(device=device,dtype=x.dtype)
   x=prev.sqrt()*clean+(1-prev).clamp_min(0).sqrt()*eps
 return x
