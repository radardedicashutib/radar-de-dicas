"""Measure motion from supplied 2D landmark/track coordinates.

This module does not find landmarks in images, run optical flow, or recognize
actions. Coordinates must be supplied by a separately validated annotation or
tracking process and must use one consistent coordinate system per track.
"""
from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class MotionStep:
    sequence_id: str
    track_id: str
    from_frame: int
    to_frame: int
    elapsed_seconds: float
    dx: float
    dy: float
    displacement: float
    velocity_x: float
    velocity_y: float
    speed: float
    acceleration: float | None


@dataclass(frozen=True)
class TrackMotionReport:
    sequence_id: str
    track_id: str
    step_count: int
    average_speed: float
    maximum_speed: float
    steps: tuple[MotionStep, ...]


def describe_motion(
    observations: Iterable[Mapping[str, object]],
    *,
    minimum_confidence: float = 0.0,
) -> tuple[TrackMotionReport, ...]:
    """Calculate per-track displacement, velocity and scalar acceleration."""
    if (not isinstance(minimum_confidence, (int, float))
            or isinstance(minimum_confidence, bool)
            or not math.isfinite(minimum_confidence)
            or not 0 <= minimum_confidence <= 1):
        raise ValueError("minimum_confidence precisa estar entre 0 e 1.")

    grouped: dict[tuple[str, str], list[tuple[int, float, float, float]]] = defaultdict(list)
    seen: set[tuple[str, str, int]] = set()
    for row in observations:
        sequence_id, track_id = row.get("sequence_id"), row.get("track_id")
        index, timestamp = row.get("frame_index"), row.get("timestamp_seconds")
        x, y = row.get("x"), row.get("y")
        confidence = row.get("confidence", 1.0)
        if not isinstance(sequence_id, str) or not sequence_id.strip():
            raise ValueError("sequence_id ausente ou inválido.")
        if not isinstance(track_id, str) or not track_id.strip():
            raise ValueError("track_id ausente ou inválido.")
        if not isinstance(index, int) or isinstance(index, bool) or index < 0:
            raise ValueError("frame_index inválido.")
        numeric = (timestamp, x, y, confidence)
        if any(not isinstance(v, (int, float)) or isinstance(v, bool)
               or not math.isfinite(v) for v in numeric):
            raise ValueError("timestamp, x, y e confidence precisam ser números finitos.")
        if timestamp < 0 or not 0 <= confidence <= 1:
            raise ValueError("timestamp ou confidence fora do intervalo permitido.")
        if confidence < minimum_confidence:
            continue
        key = (sequence_id, track_id, index)
        if key in seen:
            raise ValueError("Quadro duplicado para a mesma sequência e track.")
        seen.add(key)
        grouped[(sequence_id, track_id)].append(
            (index, float(timestamp), float(x), float(y))
        )

    reports: list[TrackMotionReport] = []
    for (sequence_id, track_id), points in sorted(grouped.items()):
        points.sort(key=lambda item: item[0])
        steps: list[MotionStep] = []
        previous_velocity: tuple[float, float] | None = None
        for earlier, later in zip(points, points[1:]):
            i0, t0, x0, y0 = earlier
            i1, t1, x1, y1 = later
            dt = t1 - t0
            if dt <= 0:
                raise ValueError("Os timestamps precisam crescer dentro de cada track.")
            dx, dy = x1 - x0, y1 - y0
            distance = math.hypot(dx, dy)
            vx, vy = dx / dt, dy / dt
            speed = distance / dt
            acceleration = None
            if previous_velocity is not None:
                acceleration = math.hypot(
                    vx - previous_velocity[0], vy - previous_velocity[1]
                ) / dt
            steps.append(MotionStep(
                sequence_id, track_id, i0, i1, dt, dx, dy, distance,
                vx, vy, speed, acceleration,
            ))
            previous_velocity = (vx, vy)
        speeds = [step.speed for step in steps]
        reports.append(TrackMotionReport(
            sequence_id, track_id, len(steps),
            sum(speeds) / len(speeds) if speeds else 0.0,
            max(speeds, default=0.0), tuple(steps),
        ))
    return tuple(reports)
