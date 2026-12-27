"""Run a split-aware reproducible experiment for the motion baseline."""
from __future__ import annotations

from collections import Counter
from typing import Iterable, Mapping

from motion_baseline import NearestCentroidMotionModel
from motion_metrics import evaluate_predictions
from motion_dataset import validate_motion_examples


def run_motion_experiment(examples: Iterable[Mapping[str, object]]) -> dict[str, object]:
    rows = list(examples)
    report = validate_motion_examples(rows)
    if not report["valid"]:
        raise ValueError("Dataset inválido: " + "; ".join(report["issues"]))
    splits: dict[str, list[Mapping[str, object]]] = {
        name: [row for row in rows if row.get("split") == name]
        for name in ("train", "validation", "test")
    }
    if any(not splits[name] for name in ("train", "validation", "test")):
        raise ValueError("O experimento exige exemplos train, validation e test.")
    group_splits: dict[str, set[str]] = {}
    for row in rows:
        group = row.get("group_id")
        split = row.get("split")
        if not isinstance(group, str) or not group.strip():
            raise ValueError("Cada exemplo precisa de group_id para evitar vazamento.")
        if split not in splits:
            raise ValueError("Divisão inválida; use train, validation ou test.")
        group_splits.setdefault(group, set()).add(str(split))
    if any(len(values) > 1 for values in group_splits.values()):
        raise ValueError("Vazamento: um group_id aparece em mais de uma divisão.")

    model = NearestCentroidMotionModel().fit(splits["train"])
    validation_rows = [
        {"label": row["label"], "predicted_label": model.predict_one(row["features"])}
        for row in splits["validation"]
    ]
    test_rows = [
        {"label": row["label"], "predicted_label": model.predict_one(row["features"])}
        for row in splits["test"]
    ]
    return {
        "model": model,
        "split_counts": {name: len(items) for name, items in splits.items()},
        "validation_metrics": evaluate_predictions(validation_rows),
        "test_metrics": evaluate_predictions(test_rows),
        "class_counts": dict(sorted(Counter(str(row["label"]) for row in rows).items())),
        "group_count": len(group_splits),
        "training_kind": "nearest_centroid_baseline",
        "generative_video_model": False,
    }
