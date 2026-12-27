"""Validate the result contract returned by a local generative backend."""
from dataclasses import dataclass

@dataclass(frozen=True)
class InferenceResult:
    request_id: str
    video_bytes: bytes
    seed: int
    width: int
    height: int
    duration_seconds: float
    model_revision: str

def validate_inference_result(result: InferenceResult, *, expected_request_id: str,
                              expected_seed: int, max_bytes: int=200*1024*1024) -> dict:
    if result.request_id!=expected_request_id or result.seed!=expected_seed:
        raise ValueError("Resultado não corresponde à solicitação de inferência.")
    if not isinstance(result.video_bytes,bytes) or len(result.video_bytes)<12 or result.video_bytes[4:8]!=b"ftyp":
        raise ValueError("O modelo não retornou um MP4 reconhecível.")
    if len(result.video_bytes)>max_bytes:
        raise ValueError("Resultado excede o limite de tamanho.")
    if (result.width,result.height)!=(576,1024) or not 0<result.duration_seconds<=10:
        raise ValueError("Metadados de vídeo fora do perfil esperado.")
    if not result.model_revision.strip():
        raise ValueError("Revisão do modelo ausente.")
    return {"valid":True,"request_id":result.request_id,"size_bytes":len(result.video_bytes),
            "model_revision":result.model_revision}
