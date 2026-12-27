"""Batch prediction with stable input order and explicit per-row failures."""
from typing import Iterable, Mapping
from motion_baseline import NearestCentroidMotionModel
from motion_prediction import predict_with_distances


def predict_batch(model: NearestCentroidMotionModel, rows: Iterable[Mapping[str, object]]) -> list[dict[str, object]]:
    results=[]
    for index,row in enumerate(rows):
        try:
            details=predict_with_distances(model,row.get("features",[]))
            results.append({"index":index,"id":row.get("id"),**details,"error":None})
        except (TypeError,ValueError,RuntimeError) as exc:
            results.append({"index":index,"id":row.get("id"),"predicted_label":None,
                            "squared_distances":{},"nearest_distance":None,"margin":None,
                            "error":str(exc)})
    return results
