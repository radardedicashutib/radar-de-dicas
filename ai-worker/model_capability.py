"""Declare and validate capabilities of an installed first-party model."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ModelCapabilities:
    model_id: str
    version: str
    image_conditioned: bool
    video_output: bool
    max_width: int
    max_height: int
    max_frames: int
    supported_fps: tuple[int, ...]

def validate_capabilities(cap: ModelCapabilities) -> dict:
    if not cap.model_id.strip() or not cap.version.strip():
        raise ValueError("Identificação e versão do modelo são obrigatórias.")
    if not cap.image_conditioned or not cap.video_output:
        raise ValueError("O modelo precisa aceitar imagem de referência e produzir vídeo.")
    if cap.max_width < 576 or cap.max_height < 1024 or cap.max_frames < 1:
        raise ValueError("Capacidade declarada insuficiente para o perfil vertical.")
    if not cap.supported_fps or any(fps not in (24,25,30) for fps in cap.supported_fps):
        raise ValueError("FPS declarado não suportado pelo motor.")
    return {"model_id":cap.model_id,"version":cap.version,
            "supports_product_reference":True,"supports_video":True}
