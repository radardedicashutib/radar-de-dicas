"""Deterministic dataset split planner for the first-party AI core.

This module assigns already-curated samples to train/validation/test splits.
It never downloads media, scrapes websites, or changes source files.
"""
from __future__ import annotations

import hashlib
from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class SplitPlan:
    assignments: dict[str, str]
    counts: dict[str, int]
    seed: str


def _score(sample_id: str, seed: str) -> int:
    digest = hashlib.sha256(f"{seed}:{sample_id}".encode("utf-8")).hexdigest()
    return int(digest[:16], 16) % 10_000


def plan_splits(
    sample_ids: Iterable[str],
    *,
    seed: str = "robo-ai-v1",
    train: float = 0.8,
    validation: float = 0.1,
    test: float = 0.1,
) -> SplitPlan:
    """Return stable split assignments independent of input order."""
    if not isinstance(seed, str) or not seed:
        raise ValueError("Informe uma seed não vazia.")
    ratios = (train, validation, test)
    if any(not isinstance(value, (int, float)) or value < 0 for value in ratios):
        raise ValueError("As proporções precisam ser números não negativos.")
    if abs(sum(ratios) - 1.0) > 1e-9 or train <= 0 or validation <= 0 or test <= 0:
        raise ValueError("As proporções devem somar 1 e cada divisão precisa ser maior que zero.")

    ids = list(sample_ids)
    if any(not isinstance(item, str) or not item.strip() for item in ids):
        raise ValueError("Todos os IDs precisam ser textos não vazios.")
    if len(ids) != len(set(ids)):
        raise ValueError("Existem IDs duplicados.")

    train_edge = int(train * 10_000)
    validation_edge = train_edge + int(validation * 10_000)
    assignments: dict[str, str] = {}
    for sample_id in sorted(ids):
        score = _score(sample_id, seed)
        if score < train_edge:
            split = "train"
        elif score < validation_edge:
            split = "validation"
        else:
            split = "test"
        assignments[sample_id] = split

    counts = Counter(assignments.values())
    return SplitPlan(
        assignments=assignments,
        counts={name: counts.get(name, 0) for name in ("train", "validation", "test")},
        seed=seed,
    )


def apply_split_plan(
    samples: Iterable[Mapping[str, object]],
    plan: SplitPlan,
) -> list[dict[str, object]]:
    """Copy sample metadata and apply planned splits; never mutate input rows."""
    rows = list(samples)
    output: list[dict[str, object]] = []
    seen: set[str] = set()
    for row in rows:
        sample_id = row.get("id")
        if not isinstance(sample_id, str) or sample_id not in plan.assignments:
            raise ValueError("A amostra não existe no plano de divisão.")
        if sample_id in seen:
            raise ValueError("Amostra duplicada ao aplicar o plano.")
        seen.add(sample_id)
        copied = dict(row)
        copied["split"] = plan.assignments[sample_id]
        output.append(copied)
    if seen != set(plan.assignments):
        raise ValueError("O plano contém amostras ausentes na lista recebida.")
    return output
