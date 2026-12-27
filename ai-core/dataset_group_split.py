"""Deterministic group-aware split planner to reduce dataset leakage.

All samples sharing a group key (for example, capture session or original
source) are assigned to the same split. This prevents near-identical frames
from one session being scattered across train/validation/test by this tool.
"""
from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class GroupSplitPlan:
    assignments: dict[str, str]
    counts: dict[str, int]
    group_assignments: dict[str, str]
    seed: str


def _score(group_key: str, seed: str) -> int:
    digest = hashlib.sha256(f"{seed}:{group_key}".encode("utf-8")).hexdigest()
    return int(digest[:16], 16) % 10_000


def plan_group_splits(
    samples: Iterable[Mapping[str, object]],
    *,
    group_field: str = "group_id",
    seed: str = "robo-group-split-v1",
    train: float = 0.8,
    validation: float = 0.1,
    test: float = 0.1,
) -> GroupSplitPlan:
    """Assign whole groups to splits; return sample and group assignments."""
    ratios = (train, validation, test)
    if not isinstance(seed, str) or not seed:
        raise ValueError("Informe uma seed não vazia.")
    if not isinstance(group_field, str) or not group_field:
        raise ValueError("Informe o campo que identifica o grupo.")
    if any(not isinstance(value, (int, float)) or value < 0 for value in ratios):
        raise ValueError("As proporções precisam ser números não negativos.")
    if abs(sum(ratios) - 1.0) > 1e-9 or any(value <= 0 for value in ratios):
        raise ValueError("As proporções devem somar 1 e cada divisão precisa ser maior que zero.")

    rows = list(samples)
    ids: set[str] = set()
    grouped: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        sample_id = row.get("id")
        group = row.get(group_field)
        if not isinstance(sample_id, str) or not sample_id.strip():
            raise ValueError("Toda amostra precisa ter um ID não vazio.")
        if sample_id in ids:
            raise ValueError("Existem IDs duplicados.")
        if not isinstance(group, str) or not group.strip():
            raise ValueError(f"A amostra {sample_id} não possui {group_field} válido.")
        ids.add(sample_id)
        grouped[group].append(sample_id)

    train_edge = int(train * 10_000)
    validation_edge = train_edge + int(validation * 10_000)
    group_assignments: dict[str, str] = {}
    assignments: dict[str, str] = {}
    for group in sorted(grouped):
        score = _score(group, seed)
        if score < train_edge:
            split = "train"
        elif score < validation_edge:
            split = "validation"
        else:
            split = "test"
        group_assignments[group] = split
        for sample_id in grouped[group]:
            assignments[sample_id] = split

    counts = Counter(assignments.values())
    return GroupSplitPlan(
        assignments=assignments,
        counts={name: counts.get(name, 0) for name in ("train", "validation", "test")},
        group_assignments=group_assignments,
        seed=seed,
    )
