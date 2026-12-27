"""Minimal deterministic DDIM-style latent sampling loop around a noise predictor."""
from __future__ import annotations
def sample_latents(initial_noise, timesteps, predict_noise, schedule):
 if not callable(predict_noise): raise TypeError("predict_noise precisa ser função.")
 if not timesteps: raise ValueError("timesteps não pode ser vazio.")
 current=initial_noise
 previous=None
 for t in timesteps:
  if not isinstance(t,int) or t<0 or t>=schedule["steps"]: raise ValueError("timestep inválido.")
  predicted=predict_noise(current,t)
  if len(predicted)!=len(current): raise ValueError("predição com tamanho incorreto.")
  alpha=schedule["alpha_bars"][t]
  clean=[(x-(1-alpha)**0.5*n)/max(alpha**0.5,1e-8) for x,n in zip(current,predicted)]
  next_t=previous
  if next_t is None: current=clean
  else:
   next_alpha=schedule["alpha_bars"][next_t]
   current=[next_alpha**0.5*x+(1-next_alpha)**0.5*n for x,n in zip(clean,predicted)]
  previous=t
 return current
