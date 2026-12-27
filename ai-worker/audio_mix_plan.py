"""Validate narration/music mix settings before local FFmpeg rendering."""
from dataclasses import dataclass


@dataclass(frozen=True)
class AudioMixPlan:
    narration_path: str
    music_path: str | None = None
    narration_gain_db: float = 0.0
    music_gain_db: float = -18.0
    fade_in_seconds: float = 0.5
    fade_out_seconds: float = 1.0


def validate_audio_plan(plan: AudioMixPlan, *, video_duration: float) -> dict:
    if not plan.narration_path.strip(): raise ValueError("A narração automática precisa de um arquivo.")
    if video_duration <= 0: raise ValueError("Duração de vídeo inválida.")
    for gain in (plan.narration_gain_db,plan.music_gain_db):
        if not -60 <= gain <= 12: raise ValueError("Ganho de áudio fora do limite.")
    if plan.fade_in_seconds < 0 or plan.fade_out_seconds < 0 or plan.fade_in_seconds+plan.fade_out_seconds > video_duration:
        raise ValueError("Fade de áudio incompatível com a duração.")
    return {"has_narration":True,"has_music":bool(plan.music_path),
            "narration_gain_db":plan.narration_gain_db,"music_gain_db":plan.music_gain_db,
            "video_duration":video_duration}
