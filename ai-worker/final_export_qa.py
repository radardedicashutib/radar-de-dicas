"""Final MP4 quality gate based on trusted ffprobe metadata."""
from typing import Mapping, Any


def validate_final_export(metadata: Mapping[str, Any], *, expected_duration: float,
                          require_audio: bool = True, tolerance_seconds: float = 1.5) -> dict:
    if metadata.get("codec")!="h264": raise ValueError("Exportação final precisa usar H.264.")
    width,height=metadata.get("width"),metadata.get("height")
    if (width,height)!=(576,1024): raise ValueError("Exportação final precisa estar em 9:16 (576x1024).")
    duration=metadata.get("duration_seconds")
    if not isinstance(duration,(int,float)) or duration<=0 or abs(duration-expected_duration)>tolerance_seconds:
        raise ValueError("Duração final não corresponde ao roteiro.")
    audio=metadata.get("audio_streams",0)
    if require_audio and audio<1: raise ValueError("Exportação final precisa conter narração/áudio.")
    size=metadata.get("size_bytes")
    if not isinstance(size,int) or size<12: raise ValueError("Tamanho do MP4 final inválido.")
    return {"passed":True,"format":"mp4","codec":"h264","resolution":"576x1024",
            "duration_seconds":duration,"audio_streams":audio,"size_bytes":size}
