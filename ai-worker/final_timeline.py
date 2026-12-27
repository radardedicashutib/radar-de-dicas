"""Validate a professional scene timeline before final video assembly."""
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class TimelineScene:
    scene_id: str
    start_seconds: float
    duration_seconds: float
    source_kind: str


def validate_timeline(scenes: Iterable[TimelineScene], *, max_duration: float = 180.0) -> dict:
    rows=list(scenes)
    if not rows: raise ValueError("A linha do tempo precisa de ao menos uma cena.")
    seen=set(); previous_end=0.0
    for scene in rows:
        if not scene.scene_id or scene.scene_id in seen: raise ValueError("Identificador de cena ausente ou repetido.")
        seen.add(scene.scene_id)
        if scene.source_kind not in {"generated_model","approved_asset"}: raise ValueError("Origem de cena não permitida.")
        if scene.start_seconds < 0 or scene.duration_seconds <= 0: raise ValueError("Tempo de cena inválido.")
        if scene.start_seconds < previous_end: raise ValueError("As cenas não podem se sobrepor.")
        previous_end=scene.start_seconds+scene.duration_seconds
    if previous_end > max_duration: raise ValueError("Duração final excede o limite.")
    return {"scene_count":len(rows),"duration_seconds":previous_end,"gap_seconds":sum(
        max(0.0, rows[i].start_seconds-(rows[i-1].start_seconds+rows[i-1].duration_seconds))
        for i in range(1,len(rows)))}
