"""Validate product-demo storyboards before any model execution."""
from dataclasses import dataclass

@dataclass(frozen=True)
class StoryBeat:
    scene_id: str
    purpose: str
    spoken_line: str
    visual_action: str
    product_visible: bool = True

ALLOWED_PURPOSES = {"hook", "problem", "demo", "benefit", "proof", "cta"}

def validate_storyboard(beats: list[StoryBeat]) -> dict:
    if not isinstance(beats, list) or not 3 <= len(beats) <= 12:
        raise ValueError("O roteiro precisa ter de 3 a 12 cenas.")
    if len({beat.scene_id for beat in beats}) != len(beats):
        raise ValueError("O roteiro contém cenas duplicadas.")
    purposes = [beat.purpose for beat in beats]
    if purposes[0] != "hook" or purposes[-1] != "cta":
        raise ValueError("O roteiro precisa começar com gancho e terminar com chamada para ação.")
    if any(p not in ALLOWED_PURPOSES for p in purposes):
        raise ValueError("Objetivo de cena não permitido.")
    if any(not beat.spoken_line.strip() or not beat.visual_action.strip() for beat in beats):
        raise ValueError("Cada cena precisa de fala e ação visual.")
    if not any(beat.purpose == "demo" and beat.product_visible for beat in beats):
        raise ValueError("O roteiro precisa demonstrar o produto visualmente.")
    return {"scene_count": len(beats), "has_hook": True, "has_demo": True, "has_cta": True}
