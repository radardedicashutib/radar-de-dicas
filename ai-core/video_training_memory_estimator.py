"""Conservative planning estimate for local video-training tensor memory.

This is arithmetic only: it does not inspect a device, allocate tensors, or
predict the true peak memory of a neural network. Use a measured benchmark
before selecting a production training configuration.
"""
from __future__ import annotations


def estimate_video_training_memory_mb(
    *,
    batch_size: int,
    frames: int,
    width: int,
    height: int,
    latent_channels: int,
    spatial_downsample: int = 8,
    temporal_downsample: int = 1,
    bytes_per_value: int = 4,
    peak_multiplier: float = 8.0,
) -> dict[str, int | float | str]:
    values = (
        batch_size, frames, width, height, latent_channels,
        spatial_downsample, temporal_downsample, bytes_per_value,
    )
    if any(not isinstance(value, int) or isinstance(value, bool) or value <= 0 for value in values):
        raise ValueError("Dimensões e fatores precisam ser inteiros positivos.")
    if not isinstance(peak_multiplier, (int, float)) or isinstance(peak_multiplier, bool):
        raise ValueError("Multiplicador de pico inválido.")
    if peak_multiplier < 1 or peak_multiplier > 64:
        raise ValueError("Multiplicador de pico deve ficar entre 1 e 64.")

    latent_frames = (frames + temporal_downsample - 1) // temporal_downsample
    latent_height = (height + spatial_downsample - 1) // spatial_downsample
    latent_width = (width + spatial_downsample - 1) // spatial_downsample
    latent_values = batch_size * latent_channels * latent_frames * latent_height * latent_width
    latent_bytes = latent_values * bytes_per_value
    raw_rgb_bytes = batch_size * 3 * frames * height * width * bytes_per_value
    estimated_peak_bytes = latent_bytes * peak_multiplier

    mib = 1024 * 1024
    return {
        "latent_shape_bcthw": f"[{batch_size},{latent_channels},{latent_frames},{latent_height},{latent_width}]",
        "latent_tensor_mb": round(latent_bytes / mib, 2),
        "raw_rgb_batch_mb": round(raw_rgb_bytes / mib, 2),
        "estimated_peak_mb": round(estimated_peak_bytes / mib, 2),
        "peak_multiplier": float(peak_multiplier),
        "warning": "Estimativa de planejamento, não medição de RAM/VRAM nem garantia de que o treino caiba.",
    }
