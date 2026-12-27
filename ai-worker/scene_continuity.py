"""Guard continuity metadata between adjacent product-video scenes."""
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class SceneContinuity:
    scene_id: str
    product_asset_sha256: str
    presenter_id: str
    wardrobe_id: str
    aspect_ratio: str = "9:16"

def validate_scene_continuity(scenes: Iterable[SceneContinuity], *, require_same_presenter: bool = True) -> dict:
    rows = list(scenes)
    if not rows:
        raise ValueError("Nenhuma cena foi informada.")
    if any(not row.scene_id.strip() for row in rows):
        raise ValueError("Cena sem identificador.")
    if len({row.scene_id for row in rows}) != len(rows):
        raise ValueError("Identificador de cena duplicado.")
    if any(row.aspect_ratio != "9:16" for row in rows):
        raise ValueError("Todas as cenas precisam manter o formato 9:16.")
    if any(not row.product_asset_sha256 or len(row.product_asset_sha256) != 64 for row in rows):
        raise ValueError("Referência de produto sem hash válido.")
    if len({row.product_asset_sha256 for row in rows}) != 1:
        raise ValueError("A referência do produto mudou entre cenas.")
    if require_same_presenter and len({row.presenter_id for row in rows}) != 1:
        raise ValueError("O apresentador mudou entre cenas.")
    return {"scene_count": len(rows), "product_locked": True,
            "presenter_locked": require_same_presenter,
            "wardrobe_changes": len({row.wardrobe_id for row in rows}) > 1}
