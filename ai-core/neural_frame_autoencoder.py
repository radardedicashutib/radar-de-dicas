"""Small first-party convolutional frame autoencoder.

This is the first neural-network prototype for spatial frame compression. It is
not a video generator: it reconstructs individual RGB frames and has no temporal
attention, text conditioning, product conditioning, or diffusion sampler.
PyTorch is an optional local research dependency; importing this module remains
safe in the standard-library-only worker environment.
"""
from __future__ import annotations

from typing import Any

try:
    import torch
    from torch import nn
    import torch.nn.functional as F
except ImportError:  # pragma: no cover - depends on optional local research setup
    torch = None
    nn = None
    F = None


class NeuralDependencyMissing(RuntimeError):
    """Raised when the optional local PyTorch dependency is unavailable."""


def _require_torch() -> None:
    if torch is None or nn is None or F is None:
        raise NeuralDependencyMissing(
            "PyTorch não está instalado neste ambiente de pesquisa local."
        )


if nn is not None:
    class ConvFrameEncoder(nn.Module):
        """Three stride-2 convolution stages mapping RGB frames to latent maps."""

        def __init__(self, latent_channels: int = 64, base_channels: int = 32):
            super().__init__()
            if latent_channels < 4 or base_channels < 8:
                raise ValueError("Canais latentes/base abaixo do mínimo suportado.")
            self.network = nn.Sequential(
                nn.Conv2d(3, base_channels, 4, stride=2, padding=1),
                nn.SiLU(inplace=True),
                nn.Conv2d(base_channels, base_channels * 2, 4, stride=2, padding=1),
                nn.GroupNorm(8, base_channels * 2),
                nn.SiLU(inplace=True),
                nn.Conv2d(base_channels * 2, latent_channels, 4, stride=2, padding=1),
                nn.GroupNorm(8, latent_channels),
                nn.SiLU(inplace=True),
            )

        def forward(self, frames):
            return self.network(frames)


    class ConvFrameDecoder(nn.Module):
        """Three stride-2 transposed convolution stages reconstruct RGB frames."""

        def __init__(self, latent_channels: int = 64, base_channels: int = 32):
            super().__init__()
            self.network = nn.Sequential(
                nn.ConvTranspose2d(latent_channels, base_channels * 2, 4, stride=2, padding=1),
                nn.GroupNorm(8, base_channels * 2),
                nn.SiLU(inplace=True),
                nn.ConvTranspose2d(base_channels * 2, base_channels, 4, stride=2, padding=1),
                nn.GroupNorm(8, base_channels),
                nn.SiLU(inplace=True),
                nn.ConvTranspose2d(base_channels, 3, 4, stride=2, padding=1),
                nn.Sigmoid(),
            )

        def forward(self, latent):
            return self.network(latent)


    class NeuralFrameAutoencoder(nn.Module):
        """Project-owned spatial autoencoder; input/output values are in [0, 1]."""

        def __init__(self, latent_channels: int = 64, base_channels: int = 32):
            super().__init__()
            if latent_channels < 8 or latent_channels % 8:
                raise ValueError("latent_channels precisa ser múltiplo de 8 e >= 8.")
            if base_channels < 8 or base_channels % 8:
                raise ValueError("base_channels precisa ser múltiplo de 8 e >= 8.")
            self.encoder = ConvFrameEncoder(latent_channels, base_channels)
            self.decoder = ConvFrameDecoder(latent_channels, base_channels)
            self.latent_channels = latent_channels
            self.base_channels = base_channels

        def encode(self, frames):
            self._validate_frames(frames)
            return self.encoder(frames)

        def decode(self, latent):
            if latent.ndim != 4 or latent.shape[1] != self.latent_channels:
                raise ValueError("Tensor latente precisa ter formato [B, C_latente, H, W].")
            return self.decoder(latent)

        def forward(self, frames):
            latent = self.encode(frames)
            return self.decode(latent)

        @staticmethod
        def _validate_frames(frames):
            if not isinstance(frames, torch.Tensor):
                raise TypeError("frames precisa ser um tensor PyTorch.")
            if frames.ndim != 4 or frames.shape[1] != 3:
                raise ValueError("frames precisa ter formato [B, 3, H, W].")
            if frames.shape[0] < 1 or frames.shape[2] < 8 or frames.shape[3] < 8:
                raise ValueError("Dimensões do lote/quadro insuficientes.")
            if frames.shape[2] % 8 or frames.shape[3] % 8:
                raise ValueError("Altura e largura precisam ser divisíveis por 8.")
            if not torch.is_floating_point(frames):
                raise TypeError("frames precisa usar ponto flutuante normalizado em [0, 1].")
            if not bool(torch.isfinite(frames).all()):
                raise ValueError("frames contém NaN ou infinito.")
            if bool((frames < 0).any()) or bool((frames > 1).any()):
                raise ValueError("frames precisa estar normalizado em [0, 1].")


def build_autoencoder(*, latent_channels: int = 64, base_channels: int = 32):
    """Build a fresh randomly initialized model; never loads/downloads weights."""
    _require_torch()
    return NeuralFrameAutoencoder(
        latent_channels=latent_channels,
        base_channels=base_channels,
    )


def reconstruction_loss(reconstructed: Any, target: Any):
    """Pixel MSE for normalized RGB frames; caller owns optimizer/training loop."""
    _require_torch()
    if not isinstance(reconstructed, torch.Tensor) or not isinstance(target, torch.Tensor):
        raise TypeError("reconstructed e target precisam ser tensores PyTorch.")
    if reconstructed.shape != target.shape:
        raise ValueError("Reconstrução e alvo precisam ter o mesmo formato.")
    if reconstructed.ndim != 4 or reconstructed.shape[1] != 3:
        raise ValueError("Tensores precisam ter formato [B, 3, H, W].")
    if not bool(torch.isfinite(reconstructed).all()) or not bool(torch.isfinite(target).all()):
        raise ValueError("Tensores contêm NaN ou infinito.")
    if bool((target < 0).any()) or bool((target > 1).any()):
        raise ValueError("O alvo precisa estar normalizado em [0, 1].")
    return F.mse_loss(reconstructed, target)
