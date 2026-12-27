"""Apply basic structural quality checks to model-produced scene metadata."""
from typing import Mapping

def validate_scene_quality(metadata: Mapping, *, expected_duration: float) -> dict:
    if metadata.get("codec")!="h264":
        raise ValueError("Cena precisa estar codificada em H.264.")
    if (metadata.get("width"),metadata.get("height"))!=(576,1024):
        raise ValueError("Cena precisa estar em 9:16 (576x1024).")
    duration=metadata.get("duration_seconds")
    if not isinstance(duration,(int,float)) or isinstance(duration,bool) or abs(duration-expected_duration)>0.75:
        raise ValueError("Duração da cena diverge do roteiro.")
    if metadata.get("has_video") is not True:
        raise ValueError("Cena não contém faixa de vídeo confirmada.")
    return {"valid":True,"codec":"h264","resolution":"576x1024","duration_seconds":duration}
