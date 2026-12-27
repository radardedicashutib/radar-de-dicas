"""Reject predictions whose nearest-centroid distance exceeds a fixed threshold.

Thresholds must be selected on validation data; this module does not calibrate probabilities.
"""
from typing import Iterable
from motion_prediction import predict_with_distances
from motion_baseline import NearestCentroidMotionModel


def predict_or_abstain(model: NearestCentroidMotionModel, features: Iterable[float], max_distance: float) -> dict[str, object]:
    import math
    if not isinstance(max_distance,(int,float)) or isinstance(max_distance,bool) or not math.isfinite(max_distance) or max_distance < 0:
        raise ValueError("Limite de distância inválido.")
    result=predict_with_distances(model,features)
    accepted=result["nearest_distance"] <= max_distance
    return {**result,"accepted":accepted,"output_label":result["predicted_label"] if accepted else None,
            "decision_rule":"nearest_squared_distance_threshold"}
