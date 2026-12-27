"""Optional PyTorch epsilon-prediction loss for latent diffusion training."""
from __future__ import annotations
try:
 import torch
except ImportError:
 torch=None
class NeuralDependencyMissing(RuntimeError): pass
def epsilon_prediction_loss(noise_predictor,noisy_latents,timesteps,noise):
 if torch is None: raise NeuralDependencyMissing("PyTorch não instalado.")
 if not isinstance(noisy_latents,torch.Tensor) or not isinstance(noise,torch.Tensor) or noisy_latents.shape!=noise.shape:
  raise ValueError("Latentes ruidosos e ruído precisam ser tensores com o mesmo formato.")
 prediction=noise_predictor(noisy_latents,timesteps)
 if prediction.shape!=noise.shape: raise ValueError("Preditor retornou formato incorreto.")
 if not bool(torch.isfinite(prediction).all()): raise ValueError("Predição contém NaN ou infinito.")
 return torch.nn.functional.mse_loss(prediction,noise)
