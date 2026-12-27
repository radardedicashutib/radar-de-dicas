"""Validate video tensor metadata without importing a tensor framework."""
from __future__ import annotations

import math


def validate_video_tensor_shape(shape, *, batch_size, frames, height, width, channels=3):
    """Require canonical [B,C,T,H,W] RGB video layout."""
    if not isinstance(shape, (list, tuple)) or len(shape) != 5:
        raise ValueError("shape precisa ter cinco dimensões [B,C,T,H,W].")
    expected = (batch_size, channels, frames, height, width)
    for actual, wanted in zip(shape, expected):
        if not isinstance(actual, int) or isinstance(actual, bool) or actual != wanted:
            raise ValueError("shape não corresponde ao contrato [B,C,T,H,W].")
    if channels != 3:
        raise ValueError("somente RGB com três canais é aceito.")
    if any(not isinstance(v, int) or isinstance(v, bool) or v <= 0 for v in expected):
        raise ValueError("dimensões esperadas precisam ser inteiros positivos.")
    return tuple(shape)


def validate_pixel_range(*, minimum, maximum, finite=True):
    """Validate observed normalized pixel bounds; does not inspect tensor data."""
    if not isinstance(finite, bool) or not finite:
        raise ValueError("tensor contém valores não finitos.")
    for name, value in (("minimum", minimum), ("maximum", maximum)):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)):
            raise ValueError(f"{name} precisa ser numérico e finito.")
    if minimum < 0 or maximum > 1 or minimum > maximum:
        raise ValueError("pixels precisam estar no intervalo [0, 1].")
    return {"minimum": float(minimum), "maximum": float(maximum)}
