"""Choose an abstention distance threshold using validation examples only."""
from typing import Iterable, Mapping
from motion_baseline import NearestCentroidMotionModel
from motion_prediction import predict_with_distances


def select_distance_threshold(model: NearestCentroidMotionModel,
                              validation_rows: Iterable[Mapping[str, object]],
                              target_coverage: float) -> dict[str, object]:
    if not isinstance(target_coverage,(int,float)) or isinstance(target_coverage,bool) or not 0 < target_coverage <= 1:
        raise ValueError("target_coverage deve estar entre 0 e 1.")
    distances=[]
    for row in validation_rows:
        details=predict_with_distances(model,row.get("features",[]))
        distances.append(details["nearest_distance"])
    if not distances:
        raise ValueError("Validação vazia.")
    ordered=sorted(distances)
    index=max(0,min(len(ordered)-1,__import__("math").ceil(target_coverage*len(ordered))-1))
    threshold=ordered[index]
    accepted=sum(distance<=threshold for distance in distances)
    return {"threshold":threshold,"target_coverage":float(target_coverage),
            "observed_validation_coverage":accepted/len(distances),
            "validation_sample_count":len(distances),
            "selection_split":"validation"}
