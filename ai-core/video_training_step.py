"""One optimizer step for first-party latent video diffusion."""
from __future__ import annotations
from video_diffusion_objective import diffusion_epsilon_loss
def train_video_diffusion_step(model,optimizer,clean_latent,condition,alpha_bars,timesteps,*,max_grad_norm=1.0):
 if max_grad_norm<=0: raise ValueError("max_grad_norm precisa ser positivo.")
 optimizer.zero_grad(set_to_none=True)
 loss=diffusion_epsilon_loss(model,clean_latent,condition,alpha_bars,timesteps)
 loss.backward()
 import torch
 norm=torch.nn.utils.clip_grad_norm_(model.parameters(),max_grad_norm)
 optimizer.step()
 return {"loss":float(loss.detach().cpu()),"gradient_norm":float(norm.detach().cpu())}
