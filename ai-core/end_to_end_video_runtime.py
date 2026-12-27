"""Verified local neural video generation and real MP4 acceptance."""
from __future__ import annotations

from pathlib import Path

from video_generation_pipeline import generate_video_latent
from video_clip_decoder import decode_video_latent
from video_frame_export import export_clip_frames
from local_mp4_encoder import encode_mp4
from mp4_acceptance import validate_real_mp4
from model_checkpoint_io import verify_checkpoint


def generate_local_mp4(
    *,
    denoiser,
    condition,
    latent_shape,
    alpha_bars,
    checkpoint_verified,
    autoencoder,
    frame_directory,
    output_path,
    fps=24,
    steps=30,
    seed=42,
    device="cpu",
    expected_width=None,
    expected_height=None,
):
    if checkpoint_verified is not True:
        raise RuntimeError("Geração bloqueada: checkpoint não verificado.")
    if denoiser is None or autoencoder is None or condition is None:
        raise ValueError("denoiser, autoencoder e condicionamento são obrigatórios.")
    if len(latent_shape) != 5 or any(not isinstance(v, int) or isinstance(v, bool) or v < 1 for v in latent_shape):
        raise ValueError("latent_shape precisa conter cinco dimensões inteiras positivas [B,C,T,H,W].")
    if not hasattr(condition, "shape") or len(condition.shape) != 2 or latent_shape[0] != condition.shape[0]:
        raise ValueError("condition precisa ser [B,D] e alinhar com latent_shape.")
    if not isinstance(fps, int) or isinstance(fps, bool) or fps < 1:
        raise ValueError("fps precisa ser inteiro positivo.")
    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 2:
        raise ValueError("steps precisa ser inteiro >= 2.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed precisa ser inteiro não negativo.")
    denoiser_channels = getattr(denoiser, "latent_channels", None)
    autoencoder_channels = getattr(autoencoder, "latent_channels", None)
    if denoiser_channels is not None and latent_shape[1] != denoiser_channels:
        raise ValueError("latent_shape incompatível com os canais do denoiser.")
    if autoencoder_channels is not None and latent_shape[1] != autoencoder_channels:
        raise ValueError("latent_shape incompatível com os canais do autoencoder.")
    condition_dim = getattr(denoiser, "condition_dim", None)
    if condition_dim is not None and condition.shape[1] != condition_dim:
        raise ValueError("condition incompatível com a dimensão esperada pelo denoiser.")
    latent = generate_video_latent(
        denoiser=denoiser,
        condition=condition,
        latent_shape=latent_shape,
        alpha_bars=alpha_bars,
        checkpoint_verified=checkpoint_verified,
        steps=steps,
        seed=seed,
        device=device,
    )
    frames = decode_video_latent(autoencoder, latent)
    paths = export_clip_frames(frames, frame_directory)
    if not paths:
        raise RuntimeError("Decodificador não produziu quadros.")
    mp4 = encode_mp4(frame_directory, output_path, fps=fps)
    acceptance = validate_real_mp4(
        mp4["path"],
        minimum_frames=2,
        expected_width=expected_width,
        expected_height=expected_height,
    )
    return {
        "mp4": mp4,
        "acceptance": acceptance,
        "frame_count": len(paths),
        "seed": seed,
        "generation_type": "latent-neural-diffusion",
        "warning": "saída experimental; fidelidade do produto e qualidade temporal exigem avaliação humana",
    }


def generate_verified_product_mp4(
    *,
    denoiser,
    condition,
    latent_shape,
    alpha_bars,
    denoiser_checkpoint,
    denoiser_manifest,
    autoencoder,
    frame_directory,
    output_path,
    fps=24,
    steps=30,
    seed=42,
    device="cpu",
    expected_width=None,
    expected_height=None,
):
    """Verify the denoiser checkpoint immediately before running local inference."""
    if not verify_checkpoint(denoiser_checkpoint, denoiser_manifest):
        raise RuntimeError("Checkpoint do denoiser ausente ou SHA-256 inválido.")
    result = generate_local_mp4(
        denoiser=denoiser,
        condition=condition,
        latent_shape=latent_shape,
        alpha_bars=alpha_bars,
        checkpoint_verified=True,
        autoencoder=autoencoder,
        frame_directory=frame_directory,
        output_path=output_path,
        fps=fps,
        steps=steps,
        seed=seed,
        device=device,
        expected_width=expected_width,
        expected_height=expected_height,
    )
    result["checkpoint_verified"] = True
    return result
