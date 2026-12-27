"""Strict tensor-independent contract for training clips."""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class VideoClipSpec:
    frames: int
    width: int
    height: int
    fps: float
    channels: int = 3


def validate_clip_spec(spec: VideoClipSpec) -> VideoClipSpec:
    if not isinstance(spec, VideoClipSpec):
        raise TypeError("spec inválida.")
    for name in ("frames", "width", "height", "channels"):
        value = getattr(spec, name)
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name} precisa ser inteiro.")
    if not isinstance(spec.fps, (int, float)) or isinstance(spec.fps, bool):
        raise ValueError("fps precisa ser numérico.")
    if not math.isfinite(float(spec.fps)):
        raise ValueError("fps precisa ser finito.")
    if spec.frames < 2 or spec.width < 8 or spec.height < 8 or spec.channels != 3 or spec.fps <= 0:
        raise ValueError("dimensões/FPS inválidos.")
    if not (spec.width * 16 == spec.height * 9 or spec.width * 9 == spec.height * 16):
        raise ValueError("clipe precisa ser 9:16 ou 16:9.")
    return spec
