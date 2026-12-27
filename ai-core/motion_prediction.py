"""Deterministic distance-based predictions; score is not calibrated probability."""
from __future__ import annotations
import math
from typing import Iterable
from motion_baseline import NearestCentroidMotionModel


def predict_with_distances(model: NearestCentroidMotionModel, features: Iterable[float]) -> dict[str, object]:
    vector = tuple(float(v) for v in features)
    if not model.centroids or len(vector) != model.feature_size or any(not math.isfinite(v) for v in vector):
        raise ValueError("Modelo treinado e vetor compatível são obrigatórios.")
    distances = {label: sum((a-b)**2 for a,b in zip(vector, centroid))
                 for label, centroid in model.centroids.items()}
    ordered = sorted(distances.items(), key=lambda item: (item[1], item[0]))
    best_label, best_distance = ordered[0]
    return {"predicted_label": best_label, "squared_distances": dict(sorted(distances.items())),
            "nearest_distance": best_distance,
            "margin": (ordered[1][1] - best_distance) if len(ordered) > 1 else None,
            "score_type": "squared_euclidean_distance_not_probability"}
