"""Portable JSON serialization for the nearest-centroid motion baseline."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from motion_baseline import NearestCentroidMotionModel

SCHEMA_VERSION = 1


def model_to_dict(model: NearestCentroidMotionModel) -> dict[str, Any]:
    if not model.centroids or model.feature_size <= 0:
        raise ValueError("Não é possível exportar um modelo ainda não treinado.")
    return {
        "schema_version": SCHEMA_VERSION,
        "model_type": "nearest_centroid_motion",
        "feature_size": model.feature_size,
        "centroids": {label: list(vector) for label, vector in sorted(model.centroids.items())},
    }


def save_model(model: NearestCentroidMotionModel, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(model_to_dict(model), ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")


def load_model(path: str | Path) -> NearestCentroidMotionModel:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Versão de artefato de modelo não suportada.")
    if raw.get("model_type") != "nearest_centroid_motion":
        raise ValueError("Tipo de modelo não suportado.")
    size, centroids = raw.get("feature_size"), raw.get("centroids")
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise ValueError("feature_size inválido.")
    if not isinstance(centroids, dict) or not centroids:
        raise ValueError("Centroides ausentes.")
    model = NearestCentroidMotionModel()
    checked: dict[str, tuple[float, ...]] = {}
    for label, vector in centroids.items():
        if not isinstance(label, str) or not label.strip() or not isinstance(vector, list):
            raise ValueError("Centroide inválido.")
        values = tuple(vector)
        if len(values) != size or any(not isinstance(v, (int, float)) or isinstance(v, bool)
                                      or not math.isfinite(v) for v in values):
            raise ValueError("Dimensão ou valor de centroide inválido.")
        checked[label] = tuple(float(v) for v in values)
    model.feature_size = size
    model.centroids = checked
    return model
