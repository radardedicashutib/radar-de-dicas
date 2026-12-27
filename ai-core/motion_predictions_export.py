"""Export labelled predictions as deterministic JSONL."""
import json
from pathlib import Path
from typing import Iterable, Mapping
from motion_baseline import NearestCentroidMotionModel


def export_predictions(model: NearestCentroidMotionModel, examples: Iterable[Mapping[str, object]], path: str | Path) -> int:
    rows=list(examples)
    if not rows: raise ValueError("Nenhum exemplo para exportar.")
    output=[]
    for row in rows:
        features=row.get("features")
        if not isinstance(features,(list,tuple)): raise ValueError("Vetor inválido.")
        output.append({"id":row.get("id"),"label":row.get("label"),
                       "predicted_label":model.predict_one(features)})
    target=Path(path)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text("".join(json.dumps(item,ensure_ascii=False,sort_keys=True)+"\n" for item in output),encoding="utf-8")
    return len(output)
