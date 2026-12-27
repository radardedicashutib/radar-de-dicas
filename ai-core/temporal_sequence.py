"""Temporal sequence validation for future motion-learning datasets.

Validates metadata for ordered frames without decoding or modifying media.
Each frame must identify a sequence, frame index, timestamp and dimensions.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class SequenceIssue:
    sequence_id: str
    code: str
    message: str


@dataclass(frozen=True)
class SequenceReport:
    sequence_count: int
    frame_count: int
    valid_sequence_count: int
    issues: tuple[SequenceIssue, ...]

    @property
    def valid(self) -> bool:
        return not self.issues


def validate_sequences(
    frames: Iterable[Mapping[str, object]],
    *,
    sequence_field: str = "sequence_id",
) -> SequenceReport:
    """Check order, timestamp monotonicity, duplicate indices and dimensions."""
    rows = list(frames)
    grouped: dict[str, list[Mapping[str, object]]] = defaultdict(list)
    issues: list[SequenceIssue] = []

    for position, frame in enumerate(rows):
        sequence_id = frame.get(sequence_field)
        if not isinstance(sequence_id, str) or not sequence_id.strip():
            issues.append(SequenceIssue(
                f"row-{position + 1}", "missing_sequence_id",
                f"Campo {sequence_field} ausente ou inválido.",
            ))
            continue
        grouped[sequence_id].append(frame)

    valid_count = 0
    for sequence_id, items in sorted(grouped.items()):
        indexed: list[tuple[int, float, int, int]] = []
        seen_indices: set[int] = set()
        malformed = False
        for frame in items:
            index = frame.get("frame_index")
            timestamp = frame.get("timestamp_seconds")
            width = frame.get("width")
            height = frame.get("height")
            if (not isinstance(index, int) or isinstance(index, bool) or index < 0
                or not isinstance(timestamp, (int, float)) or isinstance(timestamp, bool)
                or timestamp < 0
                or not isinstance(width, int) or isinstance(width, bool) or width <= 0
                or not isinstance(height, int) or isinstance(height, bool) or height <= 0):
                issues.append(SequenceIssue(
                    sequence_id, "invalid_frame_metadata",
                    "Cada quadro precisa de índice, timestamp e dimensões positivos válidos.",
                ))
                malformed = True
                continue
            if index in seen_indices:
                issues.append(SequenceIssue(
                    sequence_id, "duplicate_frame_index",
                    f"Índice de quadro repetido: {index}.",
                ))
                malformed = True
            seen_indices.add(index)
            indexed.append((index, float(timestamp), width, height))

        indexed.sort(key=lambda item: item[0])
        if len(indexed) >= 2:
            timestamps = [item[1] for item in indexed]
            if any(later <= earlier for earlier, later in zip(timestamps, timestamps[1:])):
                issues.append(SequenceIssue(
                    sequence_id, "non_monotonic_timestamps",
                    "Os timestamps precisam crescer conforme a ordem dos quadros.",
                ))
                malformed = True
            dimensions = {(item[2], item[3]) for item in indexed}
            if len(dimensions) > 1:
                issues.append(SequenceIssue(
                    sequence_id, "inconsistent_dimensions",
                    "A sequência contém quadros com dimensões diferentes.",
                ))
                malformed = True
            indices = [item[0] for item in indexed]
            if indices != list(range(indices[0], indices[-1] + 1)):
                issues.append(SequenceIssue(
                    sequence_id, "frame_index_gap",
                    "Existem lacunas nos índices dos quadros.",
                ))
                malformed = True
        if not malformed:
            valid_count += 1

    return SequenceReport(len(grouped), len(rows), valid_count, tuple(issues))
