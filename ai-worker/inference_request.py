"""Validate a self-hosted inference request independently of transport/UI code."""
from dataclasses import dataclass

@dataclass(frozen=True)
class InferenceRequest:
    request_id: str
    prompt: str
    product_reference_sha256: str
    seed: int
    duration_seconds: int
    width: int = 576
    height: int = 1024
    fps: int = 30

def validate_inference_request(req: InferenceRequest) -> dict:
    if not req.request_id.strip() or not req.prompt.strip() or len(req.prompt)>2400:
        raise ValueError("Identificação e prompt da inferência são inválidos.")
    digest=req.product_reference_sha256.lower()
    if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Hash da imagem do produto inválido.")
    if not isinstance(req.seed,int) or isinstance(req.seed,bool) or req.seed<0:
        raise ValueError("Seed inválida.")
    if not 2<=req.duration_seconds<=10 or (req.width,req.height)!=(576,1024) or req.fps not in (24,30):
        raise ValueError("Parâmetros de vídeo fora do perfil suportado.")
    return {"request_id":req.request_id,"seed":req.seed,"duration_seconds":req.duration_seconds,
            "resolution":"576x1024","fps":req.fps,"product_reference_sha256":digest}
