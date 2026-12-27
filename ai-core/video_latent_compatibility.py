"""Strict shape/range compatibility checks for the project-owned clip autoencoder."""
from __future__ import annotations


def validate_clip_latent_compatibility(autoencoder, clips):
    try:
        import torch
    except ImportError as exc:
        raise RuntimeError("PyTorch local é obrigatório para validar latentes.") from exc
    if autoencoder is None or not hasattr(autoencoder, "encode") or not hasattr(autoencoder, "decode"):
        raise TypeError("autoencoder precisa expor encode() e decode().")
    if not isinstance(clips, torch.Tensor) or clips.ndim != 5 or clips.shape[1] != 3:
        raise ValueError("clips precisa ser tensor RGB [B,3,T,H,W].")
    if not torch.is_floating_point(clips) or not bool(torch.isfinite(clips).all()):
        raise ValueError("clipes precisam ser float finitos.")
    if bool((clips < 0).any()) or bool((clips > 1).any()):
        raise ValueError("clipes precisam estar em [0,1].")
    with torch.no_grad():
        latent = autoencoder.encode(clips)
        if not isinstance(latent, torch.Tensor) or latent.ndim != 5:
            raise ValueError("encoder não retornou latente 5D.")
        if not bool(torch.isfinite(latent).all()):
            raise ValueError("encoder produziu latente não finito.")
        expected_channels = getattr(autoencoder, "latent_channels", latent.shape[1])
        if latent.shape[1] != expected_channels:
            raise ValueError("canais do latente divergem da configuração do autoencoder.")
        decoded = autoencoder.decode(latent)
    if not isinstance(decoded, torch.Tensor) or decoded.shape != clips.shape:
        raise ValueError("decoder não reconstruiu o formato original do clipe.")
    if not bool(torch.isfinite(decoded).all()) or bool((decoded < 0).any()) or bool((decoded > 1).any()):
        raise ValueError("decoder produziu RGB fora de [0,1] ou valores não finitos.")
    return {
        "compatible": True,
        "clip_shape": list(clips.shape),
        "latent_shape": list(latent.shape),
        "latent_channels": int(latent.shape[1]),
        "decoded_shape": list(decoded.shape),
        "reconstruction_mse": float(torch.nn.functional.mse_loss(decoded, clips).cpu()),
    }
