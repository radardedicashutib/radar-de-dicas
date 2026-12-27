"""Load a locally trained spatial checkpoint as the video decoder adapter."""
from __future__ import annotations

from framewise_video_autoencoder import FramewiseVideoAutoencoder
from neural_frame_autoencoder import build_autoencoder
from video_checkpoint_loader import load_verified_state_dict


def load_trained_video_autoencoder(
    checkpoint_path,
    manifest_path,
    *,
    latent_channels=64,
    base_channels=32,
    device="cpu",
):
    """Verify SHA-256, load safe weights, and expose the 5D video interface."""
    frame_model = build_autoencoder(
        latent_channels=latent_channels,
        base_channels=base_channels,
    )
    load_verified_state_dict(
        frame_model,
        checkpoint_path,
        manifest_path,
        device=device,
    )
    frame_model = frame_model.to(device).eval()
    return FramewiseVideoAutoencoder(frame_model)
