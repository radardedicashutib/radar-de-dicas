"""Decode sampled latent clips with the project's first-party 3D autoencoder."""
from __future__ import annotations
def decode_video_latent(autoencoder,latent,*,expected_frames=None,expected_height=None,expected_width=None):
 if autoencoder is None or not hasattr(autoencoder,"decode"): raise TypeError("autoencoder com decode() obrigatório.")
 if getattr(latent,"ndim",None)!=5: raise ValueError("latente precisa ser [B,C,T,H,W].")
 frames=autoencoder.decode(latent)
 if getattr(frames,"ndim",None)!=5 or not hasattr(frames,"shape") or frames.shape[1]!=3: raise ValueError("decoder não retornou RGB 5D.")
 checks=((expected_frames,frames.shape[2]),(expected_height,frames.shape[3]),(expected_width,frames.shape[4]))
 if any(want is not None and want!=got for want,got in checks): raise ValueError("dimensões decodificadas não correspondem ao solicitado.")
 return frames.clamp(0,1)
