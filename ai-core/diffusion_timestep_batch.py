"""Validate timestep indices aligned with a training batch."""
from __future__ import annotations
def validate_timestep_batch(timesteps,batch_size:int,total_steps:int):
 if batch_size<1 or total_steps<1 or len(timesteps)!=batch_size: raise ValueError("lote de timesteps inválido.")
 if any(isinstance(t,bool) or not isinstance(t,int) or t<0 or t>=total_steps for t in timesteps): raise ValueError("índice de timestep fora do intervalo.")
 return list(timesteps)
