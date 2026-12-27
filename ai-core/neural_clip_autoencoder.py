"""First-party spatiotemporal autoencoder prototype for short RGB clips.

Input layout is [B, C=3, T, H, W]. This is a reconstruction model, not a
diffusion generator and not a product/text-conditioned video generator.
PyTorch remains an optional local research dependency.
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


if nn is not None:
    class NeuralClipAutoencoder(nn.Module):
        """3D convolutional encoder/decoder that preserves temporal length."""

        def __init__(self, latent_channels: int = 32, base_channels: int = 16):
            super().__init__()
            if latent_channels < 8 or latent_channels % 8:
                raise ValueError("latent_channels precisa ser múltiplo de 8 e >= 8.")
            if base_channels < 8 or base_channels % 8:
                raise ValueError("base_channels precisa ser múltiplo de 8 e >= 8.")
            self.encoder = nn.Sequential(
                nn.Conv3d(3, base_channels, (3, 4, 4), stride=(1, 2, 2), padding=(1, 1, 1)),
                nn.SiLU(inplace=True),
                nn.Conv3d(base_channels, base_channels * 2, (3, 4, 4), stride=(1, 2, 2), padding=(1, 1, 1)),
                nn.GroupNorm(8, base_channels * 2),
                nn.SiLU(inplace=True),
                nn.Conv3d(base_channels * 2, latent_channels, (3, 4, 4), stride=(1, 2, 2), padding=(1, 1, 1)),
                nn.GroupNorm(8, latent_channels),
                nn.SiLU(inplace=True),
            )
            self.decoder = nn.Sequential(
                nn.ConvTranspose3d(latent_channels, base_channels * 2, (3, 4, 4), stride=(1, 2, 2), padding=(1, 1, 1)),
                nn.GroupNorm(8, base_channels * 2),
                nn.SiLU(inplace=True),
                nn.ConvTranspose3d(base_channels * 2, base_channels, (3, 4, 4), stride=(1, 2, 2), padding=(1, 1, 1)),
                nn.GroupNorm(8, base_channels),
                nn.SiLU(inplace=True),
                nn.ConvTranspose3d(base_channels, 3, (3, 4, 4), stride=(1, 2, 2), padding=(1, 1, 1)),
                nn.Sigmoid(),
            )
            self.latent_channels = latent_channels
            self.base_channels = base_channels

        def encode(self, clips):
            self._validate(clips)
            return self.encoder(clips)

        def decode(self, latent):
            if latent.ndim != 5 or latent.shape[1] != self.latent_channels:
                raise ValueError("Latente precisa ter formato [B, C_latente, T, H, W].")
            return self.decoder(latent)

        def forward(self, clips):
            return self.decode(self.encode(clips))

        @staticmethod
        def _validate(clips):
            if not isinstance(clips, torch.Tensor):
                raise TypeError("clips precisa ser tensor PyTorch.")
            if clips.ndim != 5 or clips.shape[1] != 3:
                raise ValueError("clips precisa ter formato [B, 3, T, H, W].")
            if clips.shape[0] < 1 or clips.shape[2] < 2:
                raise ValueError("O lote precisa conter pelo menos um clipe com dois quadros.")
            if clips.shape[3] < 8 or clips.shape[4] < 8 or clips.shape[3] % 8 or clips.shape[4] % 8:
                raise ValueError("Altura e largura precisam ser divisíveis por 8.")
            if not torch.is_floating_point(clips):
                raise TypeError("clips precisa usar ponto flutuante.")
            if not bool(torch.isfinite(clips).all()):
                raise ValueError("clips contém NaN ou infinito.")
            if bool((clips < 0).any()) or bool((clips > 1).any()):
                raise ValueError("clips precisa estar normalizado em [0, 1].")


def build_clip_autoencoder(*, latent_channels: int = 32, base_channels: int = 16):
    if torch is None or nn is None:
        raise NeuralDependencyMissing("PyTorch não está instalado neste ambiente de pesquisa local.")
    return NeuralClipAutoencoder(latent_channels, base_channels)


def clip_reconstruction_loss(reconstructed, target):
    if torch is None:
        raise NeuralDependencyMissing("PyTorch não está instalado neste ambiente de pesquisa local.")
    if not isinstance(reconstructed, torch.Tensor) or not isinstance(target, torch.Tensor):
        raise TypeError("reconstructed e target precisam ser tensores PyTorch.")
    if reconstructed.shape != target.shape or reconstructed.ndim != 5 or reconstructed.shape[1] != 3:
        raise ValueError("Reconstrução e alvo precisam ter o mesmo formato [B, 3, T, H, W].")
    if not bool(torch.isfinite(reconstructed).all()) or not bool(torch.isfinite(target).all()):
        raise ValueError("Tensores contêm NaN ou infinito.")
    if bool((target < 0).any()) or bool((target > 1).any()):
        raise ValueError("O alvo precisa estar normalizado em [0, 1].")
    return torch.nn.functional.mse_loss(reconstructed, target)
