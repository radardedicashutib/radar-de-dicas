"""Evaluate predictions separately for each capture/source group."""
from collections import defaultdict
from typing import Iterable, Mapping
from motion_metrics import evaluate_predictions


def evaluate_by_group(rows: Iterable[Mapping[str, object]]) -> dict[str, object]:
    grouped=defaultdict(list)
    for row in rows:
        group=row.get("group_id")
        if not isinstance(group,str) or not group.strip():
            raise ValueError("Cada previsão precisa de group_id.")
        grouped[group].append(row)
    if not grouped:
        raise ValueError("Nenhuma previsão para avaliar.")
    reports={group:evaluate_predictions(items) for group,items in sorted(grouped.items())}
    return {"group_count":len(reports),"groups":reports,
            "worst_group_accuracy":min(report["accuracy"] for report in reports.values())}
