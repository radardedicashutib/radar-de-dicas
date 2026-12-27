"""Build deterministic fixed-length temporal clips from validated frame records.

This prepares clip manifests only. It does not decode pixels, estimate optical
flow, infer actions, or train a model.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class TemporalClip:
    clip_id: str
    sequence_id: str
    frame_ids: tuple[str, ...]
    start_seconds: float
    end_seconds: float
    frame_count: int


def build_temporal_clips(
    frames: Iterable[Mapping[str, object]],
    *,
    frames_per_clip: int = 8,
    stride: int = 4,
    max_timestamp_gap: float = 0.25,
) -> list[TemporalClip]:
    """Create ordered windows; discard windows containing temporal gaps."""
    if not isinstance(frames_per_clip, int) or isinstance(frames_per_clip, bool) or frames_per_clip < 2:
        raise ValueError("frames_per_clip precisa ser inteiro >= 2.")
    if not isinstance(stride, int) or isinstance(stride, bool) or stride < 1:
        raise ValueError("stride precisa ser inteiro positivo.")
    if not isinstance(max_timestamp_gap, (int, float)) or isinstance(max_timestamp_gap, bool) or max_timestamp_gap <= 0:
        raise ValueError("max_timestamp_gap precisa ser positivo.")

    grouped: dict[str, list[tuple[int, float, str]]] = defaultdict(list)
    seen_ids: set[str] = set()
    for frame in frames:
        sequence_id = frame.get("sequence_id")
        frame_id = frame.get("id")
        index = frame.get("frame_index")
        timestamp = frame.get("timestamp_seconds")
        if not isinstance(sequence_id, str) or not sequence_id.strip():
            raise ValueError("Cada quadro precisa de sequence_id.")
        if not isinstance(frame_id, str) or not frame_id.strip() or frame_id in seen_ids:
            raise ValueError("Cada quadro precisa de ID único.")
        if not isinstance(index, int) or isinstance(index, bool) or index < 0:
            raise ValueError("frame_index inválido.")
        if not isinstance(timestamp, (int, float)) or isinstance(timestamp, bool) or timestamp < 0:
            raise ValueError("timestamp_seconds inválido.")
        seen_ids.add(frame_id)
        grouped[sequence_id].append((index, float(timestamp), frame_id))

    clips: list[TemporalClip] = []
    for sequence_id in sorted(grouped):
        ordered = sorted(grouped[sequence_id], key=lambda item: item[0])
        if len({item[0] for item in ordered}) != len(ordered):
            raise ValueError(f"Índice de quadro duplicado em {sequence_id}.")
        for start in range(0, len(ordered) - frames_per_clip + 1, stride):
            window = ordered[start:start + frames_per_clip]
            indices = [item[0] for item in window]
            timestamps = [item[1] for item in window]
            if indices != list(range(indices[0], indices[0] + frames_per_clip)):
                continue
            gaps = [later - earlier for earlier, later in zip(timestamps, timestamps[1:])]
            if any(gap <= 0 or gap > max_timestamp_gap for gap in gaps):
                continue
            clips.append(TemporalClip(
                clip_id=f"{sequence_id}:{indices[0]}-{indices[-1]}",
                sequence_id=sequence_id,
                frame_ids=tuple(item[2] for item in window),
                start_seconds=timestamps[0],
                end_seconds=timestamps[-1],
                frame_count=len(window),
            ))
    return clips
