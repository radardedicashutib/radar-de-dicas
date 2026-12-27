"""Actual epsilon-prediction training objective for latent video diffusion."""
from __future__ import annotations
try: import torch
except ImportError: torch=None
class NeuralDependencyMissing(RuntimeError): pass
def diffusion_epsilon_loss(model,clean_latent,condition,alpha_bars,timesteps,noise=None):
 if torch is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 if clean_latent.ndim!=5 or condition.ndim!=2: raise ValueError("formatos de latente/condição inválidos.")
 if timesteps.ndim!=1 or timesteps.shape[0]!=clean_latent.shape[0]: raise ValueError("timesteps precisa ser [B].")
 if alpha_bars.ndim!=1 or bool((timesteps<0).any()) or bool((timesteps>=alpha_bars.numel()).any()): raise ValueError("schedule/timesteps inválidos.")
 if not bool(torch.isfinite(alpha_bars).all()) or bool((alpha_bars<=0).any()) or bool((alpha_bars>1).any()): raise ValueError("alpha_bars inválido.")
 noise=torch.randn_like(clean_latent) if noise is None else noise
 if noise.shape!=clean_latent.shape: raise ValueError("noise e latente precisam ter mesmo formato.")
 a=alpha_bars.to(clean_latent.device,dtype=clean_latent.dtype)[timesteps].view(-1,1,1,1,1)
 noisy=a.sqrt()*clean_latent+(1-a).clamp_min(0).sqrt()*noise
 predicted=model(noisy,condition,timesteps.to(device=clean_latent.device,dtype=torch.long))
 if predicted.shape!=noise.shape: raise ValueError("modelo retornou shape incompatível.")
 return torch.nn.functional.mse_loss(predicted,noise)
