"""Class-balance diagnostics for labelled motion datasets."""
from collections import Counter
from typing import Iterable, Mapping


def class_balance(examples: Iterable[Mapping[str, object]]) -> dict[str, object]:
    rows = list(examples)
    if not rows:
        raise ValueError("Dataset vazio.")
    labels = []
    for row in rows:
        label = row.get("label")
        if not isinstance(label, str) or not label.strip():
            raise ValueError("Todo exemplo precisa de rótulo válido.")
        labels.append(label)
    counts = dict(sorted(Counter(labels).items()))
    total = len(labels)
    largest = max(counts.values())
    smallest = min(counts.values())
    return {"sample_count": total, "class_counts": counts,
            "class_proportions": {k: v / total for k, v in counts.items()},
            "imbalance_ratio": largest / smallest,
            "balanced": largest == smallest}
