"""Adapt the trained 2D frame autoencoder to the 5D video latent contract.

The adapter processes each frame independently. It is a shape-compatible bridge,
not a temporal autoencoder and not evidence of trained/generative quality.
"""
from __future__ import annotations


class FramewiseVideoAutoencoder:
    """Expose encode/decode for [B,C,T,H,W] using a 2D frame autoencoder."""

    def __init__(self, frame_autoencoder):
        if frame_autoencoder is None or not all(
            hasattr(frame_autoencoder, name) for name in ("encode", "decode")
        ):
            raise TypeError("frame_autoencoder precisa implementar encode() e decode().")
        self.frame_autoencoder = frame_autoencoder
        self.latent_channels = getattr(frame_autoencoder, "latent_channels", None)
        if not isinstance(self.latent_channels, int) or self.latent_channels < 1:
            raise ValueError("frame_autoencoder precisa declarar latent_channels.")

    def encode(self, video):
        if getattr(video, "ndim", None) != 5 or video.shape[1] != 3:
            raise ValueError("video precisa ser [B,3,T,H,W].")
        batch, channels, frames, height, width = video.shape
        flat = video.permute(0, 2, 1, 3, 4).reshape(batch * frames, channels, height, width)
        latent = self.frame_autoencoder.encode(flat)
        if getattr(latent, "ndim", None) != 4 or latent.shape[0] != batch * frames:
            raise ValueError("encoder de quadros retornou formato inválido.")
        return latent.reshape(batch, frames, *latent.shape[1:]).permute(0, 2, 1, 3, 4).contiguous()

    def decode(self, latent):
        if getattr(latent, "ndim", None) != 5 or latent.shape[1] != self.latent_channels:
            raise ValueError("latent precisa ser [B,C_latente,T,H,W].")
        batch, channels, frames, height, width = latent.shape
        flat = latent.permute(0, 2, 1, 3, 4).reshape(batch * frames, channels, height, width)
        decoded = self.frame_autoencoder.decode(flat)
        if getattr(decoded, "ndim", None) != 4 or decoded.shape[:2] != (batch * frames, 3):
            raise ValueError("decoder de quadros retornou formato inválido.")
        return decoded.reshape(batch, frames, 3, *decoded.shape[-2:]).permute(0, 2, 1, 3, 4).contiguous()
