"""Transparent pixel-level product-reference and temporal-continuity metrics.

These are diagnostic proxies, not semantic recognition or a perceptual-quality score.
Product masks/crops must be aligned by a human or a separately validated annotation
process; no third-party vision model is used.
"""
from __future__ import annotations


def evaluate_product_fidelity_and_temporal_continuity(
    generated_clip, product_reference, *, product_masks=None,
):
    try:
        import torch
        import torch.nn.functional as F
    except ImportError as exc:
        raise RuntimeError("PyTorch local é obrigatório para avaliação.") from exc
    if not isinstance(generated_clip, torch.Tensor) or generated_clip.ndim != 5 or generated_clip.shape[1] != 3:
        raise ValueError("generated_clip precisa ser [B,3,T,H,W].")
    if not isinstance(product_reference, torch.Tensor) or product_reference.ndim != 4 or product_reference.shape[1] != 3:
        raise ValueError("product_reference precisa ser [B,3,H,W].")
    b, _, t, h, w = generated_clip.shape
    if product_reference.shape[0] != b or t < 2:
        raise ValueError("referência precisa alinhar ao lote e o clipe ter ao menos dois quadros.")
    if generated_clip.device != product_reference.device:
        raise ValueError("clipe e referência precisam estar no mesmo dispositivo.")
    if not bool(torch.isfinite(generated_clip).all()) or not bool(torch.isfinite(product_reference).all()):
        raise ValueError("entradas contêm NaN ou infinito.")
    if bool((generated_clip < 0).any()) or bool((generated_clip > 1).any()) or bool((product_reference < 0).any()) or bool((product_reference > 1).any()):
        raise ValueError("imagens precisam estar normalizadas em [0,1].")
    if product_masks is None:
        raise ValueError("máscaras alinhadas do produto são obrigatórias para medir fidelidade.")
    if not isinstance(product_masks, torch.Tensor) or product_masks.shape != (b, 1, t, h, w):
        raise ValueError("product_masks precisa ser [B,1,T,H,W] alinhado aos quadros.")
    if not bool(torch.isfinite(product_masks).all()) or bool((product_masks < 0).any()) or bool((product_masks > 1).any()):
        raise ValueError("máscaras precisam estar em [0,1] e conter valores finitos.")
    reference = F.interpolate(product_reference, size=(h, w), mode="bilinear", align_corners=False)
    reference = reference.unsqueeze(2).expand(-1, -1, t, -1, -1)
    mask = product_masks.expand(-1, 3, -1, -1, -1)
    denom = mask.sum().clamp_min(1.0)
    mae = ((generated_clip - reference).abs() * mask).sum() / denom
    mse = (((generated_clip - reference) ** 2) * mask).sum() / denom
    psnr = float((-10.0 * torch.log10(mse.clamp_min(1e-12))).cpu())
    frames = generated_clip.permute(0, 2, 1, 3, 4)
    first = frames[:, 1:] - frames[:, :-1]
    frame_delta = first.abs().mean()
    acceleration = (first[:, 1:] - first[:, :-1]).abs().mean() if t > 2 else torch.zeros((), device=frames.device)
    return {
        "product_roi_mae": float(mae.cpu()),
        "product_roi_psnr_db": psnr,
        "temporal_frame_delta_mae": float(frame_delta.cpu()),
        "temporal_acceleration_delta_mae": float(acceleration.cpu()),
        "metric_scope": "aligned-pixel-proxies-not-semantic-or-perceptual-quality",
    }
