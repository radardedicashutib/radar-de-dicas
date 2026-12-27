"""Reject local inference requests that exceed explicitly configured resource limits."""
from dataclasses import dataclass

@dataclass(frozen=True)
class ComputeBudget:
    max_frames: int = 1800
    max_pixels_per_frame: int = 589824
    max_memory_mb: int = 8192
    max_seconds: int = 60

def validate_compute_budget(*, frames: int, width: int, height: int,
                            estimated_memory_mb: int, budget: ComputeBudget = ComputeBudget()) -> dict:
    values=(frames,width,height,estimated_memory_mb)
    if any(not isinstance(v,int) or isinstance(v,bool) or v <= 0 for v in values):
        raise ValueError("Estimativa de recursos inválida.")
    if frames > budget.max_frames or width*height > budget.max_pixels_per_frame:
        raise ValueError("Renderização excede o limite de quadros ou resolução.")
    if estimated_memory_mb > budget.max_memory_mb:
        raise ValueError("Memória estimada excede o orçamento local.")
    duration=frames/30
    if duration > budget.max_seconds:
        raise ValueError("Duração excede o limite desta execução local.")
    return {"frames":frames,"pixels_per_frame":width*height,
            "estimated_memory_mb":estimated_memory_mb,"duration_seconds":duration,"within_budget":True}
