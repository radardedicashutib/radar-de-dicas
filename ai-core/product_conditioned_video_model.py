"""End-to-end first-party product/text-conditioned temporal video denoiser.

This module connects the project's trainable text and product-image encoders,
fusion network, timestep-conditioned 3D denoiser, and temporal self-attention.
All weights are initialized from scratch; this is an untrained research model.
"""
from __future__ import annotations

try:
    import torch
    from torch import nn
except ImportError:  # pragma: no cover
    torch = None
    nn = None


class NeuralDependencyMissing(RuntimeError):
    pass


def build_product_conditioned_video_model(
    *, vocab_size, latent_channels=64, text_dim=128, image_dim=128,
    condition_dim=256, hidden_channels=64, max_length=128,
):
    if nn is None:
        raise NeuralDependencyMissing("PyTorch não instalado.")
    from product_conditioning_runtime import build_product_conditioning_runtime
    from video_conditioned_denoiser import build_video_conditioned_denoiser

    conditioning = build_product_conditioning_runtime(
        vocab_size=vocab_size, text_dim=text_dim, image_dim=image_dim,
        condition_dim=condition_dim, max_length=max_length,
    )
    denoiser = build_video_conditioned_denoiser(
        latent_channels=latent_channels, condition_dim=condition_dim,
        hidden_channels=hidden_channels,
    )
    return ProductConditionedVideoModel(conditioning, denoiser)


class ProductConditionedVideoModel(nn.Module if nn is not None else object):
    """Predicts latent video noise from text, product image and diffusion timestep."""

    def __init__(self, conditioning, denoiser):
        if nn is not None:
            super().__init__()
        if conditioning is None or denoiser is None:
            raise ValueError("conditioning e denoiser são obrigatórios.")
        self.conditioning = conditioning
        self.denoiser = denoiser

    def forward(self, noisy_latent, token_ids, product_image, timesteps):
        if torch is None:
            raise NeuralDependencyMissing("PyTorch não instalado.")
        if noisy_latent.ndim != 5:
            raise ValueError("noisy_latent precisa ser [B,C,T,H,W].")
        if token_ids.ndim != 2 or product_image.ndim != 4:
            raise ValueError("token_ids precisa ser [B,L] e product_image [B,3,H,W].")
        batch = noisy_latent.shape[0]
        if token_ids.shape[0] != batch or product_image.shape[0] != batch:
            raise ValueError("lote de latentes, tokens e imagens precisa estar alinhado.")
        if noisy_latent.device != token_ids.device or noisy_latent.device != product_image.device:
            raise ValueError("latentes, tokens e imagens precisam estar no mesmo dispositivo.")
        condition = self.conditioning(token_ids, product_image)
        return self.denoiser(noisy_latent, condition, timesteps)

