"""Create a JSON-safe summary without serializing executable model objects."""
import json
from pathlib import Path
from typing import Mapping, Any


def export_experiment_summary(experiment: Mapping[str, Any], path: str | Path) -> None:
    required=("split_counts","validation_metrics","test_metrics","training_kind","generative_video_model")
    if any(key not in experiment for key in required):
        raise ValueError("Relatório de experimento incompleto.")
    summary={key:experiment[key] for key in required}
    summary["group_count"]=experiment.get("group_count",0)
    encoded=json.dumps(summary,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)
    target=Path(path); target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(encoded+"\n",encoding="utf-8")
