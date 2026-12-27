"""Evaluate labelled motion predictions with transparent class metrics."""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Iterable, Mapping


def evaluate_predictions(rows: Iterable[Mapping[str, object]]) -> dict[str, object]:
    pairs: list[tuple[str, str]] = []
    for row in rows:
        actual, predicted = row.get("label"), row.get("predicted_label")
        if not isinstance(actual, str) or not actual.strip() or not isinstance(predicted, str) or not predicted.strip():
            raise ValueError("Cada resultado precisa de label e predicted_label válidos.")
        pairs.append((actual, predicted))
    if not pairs:
        raise ValueError("É necessário fornecer previsões para avaliação.")
    labels = sorted({actual for actual, _ in pairs} | {predicted for _, predicted in pairs})
    confusion: dict[str, dict[str, int]] = {a: {p: 0 for p in labels} for a in labels}
    for actual, predicted in pairs:
        confusion[actual][predicted] += 1
    class_metrics: dict[str, dict[str, float | int]] = {}
    for label in labels:
        tp = confusion[label][label]
        fp = sum(confusion[actual][label] for actual in labels if actual != label)
        fn = sum(confusion[label][predicted] for predicted in labels if predicted != label)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        support = sum(confusion[label].values())
        class_metrics[label] = {"precision": precision, "recall": recall, "f1": f1, "support": support}
    correct = sum(actual == predicted for actual, predicted in pairs)
    return {
        "sample_count": len(pairs),
        "accuracy": correct / len(pairs),
        "macro_f1": sum(float(m["f1"]) for m in class_metrics.values()) / len(class_metrics),
        "classes": class_metrics,
        "confusion_matrix": confusion,
    }
