"""First-party render contract: deterministic constraints for a vertical product video."""
from dataclasses import dataclass

@dataclass(frozen=True)
class RenderContract:
    width: int = 576
    height: int = 1024
    fps: int = 30
    min_scene_seconds: float = 1.0
    max_scene_seconds: float = 12.0
    max_total_seconds: float = 60.0
    max_scenes: int = 12

def validate_render_contract(contract: RenderContract, scene_durations: list[float]) -> dict:
    if (contract.width, contract.height) != (576, 1024):
        raise ValueError("O formato profissional precisa ser vertical 576x1024.")
    if contract.fps not in (24, 25, 30):
        raise ValueError("Taxa de quadros não permitida.")
    if not scene_durations or len(scene_durations) > contract.max_scenes:
        raise ValueError("Quantidade de cenas fora do limite.")
    if any(not isinstance(v, (int, float)) or isinstance(v, bool) or
           v < contract.min_scene_seconds or v > contract.max_scene_seconds for v in scene_durations):
        raise ValueError("Duração individual de cena inválida.")
    total = sum(scene_durations)
    if total > contract.max_total_seconds:
        raise ValueError("Duração total excede o contrato de renderização.")
    return {"width": contract.width, "height": contract.height, "fps": contract.fps,
            "scene_count": len(scene_durations), "duration_seconds": total}
