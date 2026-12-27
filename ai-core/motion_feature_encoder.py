"""Encode supplied landmark tracks into fixed-size numeric motion features.

This is a deterministic feature-preparation baseline, not a trained model.
It requires pre-existing 2D observations and never reads image/video pixels.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Iterable, Mapping


def encode_motion_windows(
    observations: Iterable[Mapping[str, object]],
    *,
    frames_per_window: int,
    stride: int = 1,
    normalize_translation: bool = True,
    normalize_scale: bool = True,
) -> list[dict[str, object]]:
    """Return fixed-length coordinate/velocity vectors for contiguous tracks."""
    if not isinstance(frames_per_window, int) or isinstance(frames_per_window, bool) or frames_per_window < 2:
        raise ValueError("frames_per_window precisa ser inteiro >= 2.")
    if not isinstance(stride, int) or isinstance(stride, bool) or stride < 1:
        raise ValueError("stride precisa ser inteiro positivo.")

    grouped: dict[tuple[str, str], list[tuple[int, float, float, float, str]]] = defaultdict(list)
    seen: set[tuple[str, str, int]] = set()
    for row in observations:
        sequence_id, track_id, label = row.get("sequence_id"), row.get("track_id"), row.get("label")
        index, timestamp, x, y = (row.get(k) for k in ("frame_index", "timestamp_seconds", "x", "y"))
        if not isinstance(sequence_id, str) or not sequence_id.strip():
            raise ValueError("sequence_id ausente.")
        if not isinstance(track_id, str) or not track_id.strip():
            raise ValueError("track_id ausente.")
        if not isinstance(label, str) or not label.strip():
            raise ValueError("Cada observação precisa de um rótulo de ação.")
        if not isinstance(index, int) or isinstance(index, bool) or index < 0:
            raise ValueError("frame_index inválido.")
        values = (timestamp, x, y)
        if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) for v in values):
            raise ValueError("timestamp e coordenadas precisam ser números finitos.")
        if timestamp < 0:
            raise ValueError("timestamp não pode ser negativo.")
        key = (sequence_id, track_id, index)
        if key in seen:
            raise ValueError("Quadro duplicado para a mesma sequência e track.")
        seen.add(key)
        grouped[(sequence_id, track_id)].append((index, float(timestamp), float(x), float(y), label))

    encoded: list[dict[str, object]] = []
    for (sequence_id, track_id), rows in sorted(grouped.items()):
        rows.sort(key=lambda item: item[0])
        for start in range(0, len(rows) - frames_per_window + 1, stride):
            window = rows[start:start + frames_per_window]
            indices = [r[0] for r in window]
            times = [r[1] for r in window]
            labels = {r[4] for r in window}
            if indices != list(range(indices[0], indices[0] + frames_per_window)):
                continue
            if any(b <= a for a, b in zip(times, times[1:])):
                continue
            if len(labels) != 1:
                continue
            coords = [(r[2], r[3]) for r in window]
            origin_x, origin_y = coords[0] if normalize_translation else (0.0, 0.0)
            shifted = [(x - origin_x, y - origin_y) for x, y in coords]
            scale = max((math.hypot(x, y) for x, y in shifted), default=0.0) if normalize_scale else 1.0
            if normalize_scale and scale > 0:
                shifted = [(x / scale, y / scale) for x, y in shifted]
            features: list[float] = []
            for (x, y), (nx, ny) in zip(coords, shifted):
                features.extend((nx, ny))
            for i in range(1, len(shifted)):
                dt = times[i] - times[i - 1]
                features.extend(((shifted[i][0] - shifted[i - 1][0]) / dt,
                                 (shifted[i][1] - shifted[i - 1][1]) / dt))
            encoded.append({
                "sequence_id": sequence_id,
                "track_id": track_id,
                "start_frame": indices[0],
                "end_frame": indices[-1],
                "label": next(iter(labels)),
                "feature_count": len(features),
                "features": tuple(features),
            })
    return encoded
