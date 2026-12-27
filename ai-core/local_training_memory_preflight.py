"""Conservative local training preflight based on estimated tensor memory.

This is a planning gate only. It does not allocate tensors or verify actual
runtime peak memory, device support, model weights, or dataset authorization.
"""
from __future__ import annotations

try:
    from .video_training_memory_estimator import estimate_video_training_memory_mb
except ImportError:
    from video_training_memory_estimator import estimate_video_training_memory_mb


def evaluate_local_training_memory(
    *,
    available_memory_mb: int,
    reserve_memory_mb: int,
    batch_size: int,
    frames: int,
    width: int,
    height: int,
    latent_channels: int,
    peak_multiplier: float = 8.0,
) -> dict:
    for name, value in (
        ("available_memory_mb", available_memory_mb),
        ("reserve_memory_mb", reserve_memory_mb),
    ):
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError(f"{name} precisa ser inteiro não negativo.")
    if reserve_memory_mb >= available_memory_mb:
        raise ValueError("A reserva precisa ser menor que a memória disponível.")

    estimate = estimate_video_training_memory_mb(
        batch_size=batch_size,
        frames=frames,
        width=width,
        height=height,
        latent_channels=latent_channels,
        peak_multiplier=peak_multiplier,
    )
    usable_memory_mb = available_memory_mb - reserve_memory_mb
    estimated_peak_mb = float(estimate["estimated_peak_mb"])
    fits_estimate = estimated_peak_mb <= usable_memory_mb

    return {
        "status": "estimate_within_memory_budget" if fits_estimate else "blocked_by_memory_estimate",
        "ready_to_train": False,
        "available_memory_mb": available_memory_mb,
        "reserve_memory_mb": reserve_memory_mb,
        "usable_memory_mb": usable_memory_mb,
        "estimated_peak_mb": estimated_peak_mb,
        "estimate": estimate,
        "reason": (
            "A estimativa cabe na margem definida; ainda é obrigatório medir o pico real."
            if fits_estimate
            else "A estimativa excede a memória utilizável; reduza o lote ou as dimensões e meça novamente."
        ),
    }
