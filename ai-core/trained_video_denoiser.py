"""Construct and load a first-party denoiser from a SHA-256 verified local checkpoint."""
from __future__ import annotations

from video_checkpoint_loader import load_verified_state_dict
from video_conditioned_denoiser import build_video_conditioned_denoiser


def load_trained_video_denoiser(
    checkpoint_path,
    manifest_path,
    *,
    latent_channels=32,
    condition_dim=256,
    hidden_channels=64,
    device="cpu",
):
    model = build_video_conditioned_denoiser(
        latent_channels=latent_channels,
        condition_dim=condition_dim,
        hidden_channels=hidden_channels,
    )
    load_verified_state_dict(
        model, checkpoint_path, manifest_path, device=device
    )
    return model.to(device).eval()
