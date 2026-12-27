"""Composable latent-video generation pipeline; requires trained local weights."""
from __future__ import annotations
class VideoGenerationNotReady(RuntimeError): pass
def generate_video_latent(*,denoiser,condition,latent_shape,alpha_bars,checkpoint_verified,steps=30,seed=42,device="cpu"):
 if checkpoint_verified is not True: raise VideoGenerationNotReady("Checkpoint próprio não foi verificado; geração bloqueada.")
 if denoiser is None or condition is None: raise ValueError("modelo e condicionamento são obrigatórios.")
 from video_diffusion_sampler import sample_video_latent
 return sample_video_latent(denoiser,condition,latent_shape,alpha_bars,steps=steps,seed=seed,device=device)
