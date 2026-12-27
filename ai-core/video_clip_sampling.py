"""Deterministic temporal sampling plan for local video preprocessing.

This module plans frame indices only. It does not decode, resize, upload, or
modify source videos.
"""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class ClipSamplingPlan:
    source_frames: int
    source_fps: float
    target_fps: float
    clip_seconds: float
    clip_count: int
    frame_indices: tuple[tuple[int, ...], ...]
    dropped_tail_frames: int


def build_clip_sampling_plan(
    *,
    source_frames: int,
    source_fps: float,
    target_fps: float = 8.0,
    clip_seconds: float = 2.0,
    stride_seconds: float | None = None,
) -> ClipSamplingPlan:
    if not isinstance(source_frames, int) or isinstance(source_frames, bool) or source_frames < 2:
        raise ValueError("source_frames precisa ser inteiro >= 2.")
    for name, value in (("source_fps", source_fps), ("target_fps", target_fps), ("clip_seconds", clip_seconds)):
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)) or value <= 0:
            raise ValueError(f"{name} precisa ser finito e positivo.")
    if target_fps > source_fps:
        raise ValueError("target_fps não pode exceder source_fps.")
    if stride_seconds is None:
        stride_seconds = clip_seconds
    if not isinstance(stride_seconds, (int, float)) or isinstance(stride_seconds, bool) or not math.isfinite(float(stride_seconds)) or stride_seconds <= 0:
        raise ValueError("stride_seconds precisa ser finito e positivo.")

    source_duration = source_frames / float(source_fps)
    frames_per_clip = max(2, int(round(float(target_fps) * float(clip_seconds))))
    source_step = float(source_fps) / float(target_fps)
    clip_stride = max(1, int(round(float(stride_seconds) * float(source_fps))))
    max_start = source_frames - 1
    plans: list[tuple[int, ...]] = []
    start = 0
    while start + (frames_per_clip - 1) * source_step <= max_start + 1e-9:
        indices = tuple(min(max_start, int(round(start + i * source_step))) for i in range(frames_per_clip))
        if len(set(indices)) != len(indices):
            raise ValueError("amostragem gerou índices repetidos; reduza target_fps.")
        plans.append(indices)
        start += clip_stride
    if not plans:
        raise ValueError("vídeo curto demais para formar um clipe completo.")
    last_used = max(indices[-1] for indices in plans)
    return ClipSamplingPlan(
        source_frames=source_frames,
        source_fps=float(source_fps),
        target_fps=float(target_fps),
        clip_seconds=float(clip_seconds),
        clip_count=len(plans),
        frame_indices=tuple(plans),
        dropped_tail_frames=max(0, source_frames - 1 - last_used),
    )
