"""Validate numeric motion examples before baseline training."""
from __future__ import annotations

import math
from collections import Counter
from typing import Iterable, Mapping


def validate_motion_examples(examples: Iterable[Mapping[str, object]]) -> dict[str, object]:
    rows = list(examples)
    issues: list[str] = []
    labels: Counter[str] = Counter()
    feature_size: int | None = None
    ids: set[tuple[str, str, int]] = set()
    for position, row in enumerate(rows):
        sequence, track, label = row.get("sequence_id"), row.get("track_id"), row.get("label")
        start, features = row.get("start_frame"), row.get("features")
        if not isinstance(sequence, str) or not sequence.strip():
            issues.append(f"row {position}: sequence_id ausente")
        if not isinstance(track, str) or not track.strip():
            issues.append(f"row {position}: track_id ausente")
        if not isinstance(label, str) or not label.strip():
            issues.append(f"row {position}: label ausente")
        if not isinstance(start, int) or isinstance(start, bool) or start < 0:
            issues.append(f"row {position}: start_frame inválido")
        if not isinstance(features, (list, tuple)) or not features:
            issues.append(f"row {position}: vetor de atributos vazio ou inválido")
            continue
        if any(not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v) for v in features):
            issues.append(f"row {position}: vetor contém valor não finito")
            continue
        if feature_size is None:
            feature_size = len(features)
        elif len(features) != feature_size:
            issues.append(f"row {position}: tamanho de vetor inconsistente")
        if isinstance(sequence, str) and isinstance(track, str) and isinstance(start, int):
            key = (sequence, track, start)
            if key in ids:
                issues.append(f"row {position}: exemplo duplicado")
            ids.add(key)
        if isinstance(label, str) and label.strip():
            labels[label] += 1
    return {
        "valid": not issues,
        "example_count": len(rows),
        "feature_size": feature_size or 0,
        "class_counts": dict(sorted(labels.items())),
        "issues": tuple(issues),
    }
