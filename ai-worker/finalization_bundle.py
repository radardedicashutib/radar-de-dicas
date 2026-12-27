"""Compose the already-built local finishing stages into one deterministic export gate."""
from __future__ import annotations
from pathlib import Path
from typing import Mapping
from audio_mix_plan import AudioMixPlan
from audio_muxer import mux_audio
from final_export_qa import validate_final_export
from render_package import build_render_manifest

class FinalizationError(RuntimeError):
    pass

def finalize_render(video_mp4: bytes, *, job_id: str, product_name: str,
                    scene_ids: list[str], expected_duration: float,
                    narration: bytes | None = None, music: bytes | None = None,
                    audio_plan: AudioMixPlan | None = None,
                    subtitle_srt: str | None = None, ffmpeg_path: str = "ffmpeg",
                    probe_metadata: Mapping | None = None) -> tuple[bytes, dict]:
    """Finish with local FFmpeg when audio is supplied, then QA and hash the package.

    Voice/music synthesis is intentionally not performed here; inputs must be generated
    by a future first-party local model component.
    """
    final_mp4 = video_mp4
    if audio_plan is not None:
        if narration is None:
            raise FinalizationError("A narração precisa ser fornecida para a mixagem.")
        final_mp4 = mux_audio(video_mp4, narration, music, audio_plan,
                              video_duration=expected_duration, ffmpeg_path=ffmpeg_path)
    if probe_metadata is None:
        raise FinalizationError("Metadados reais do FFprobe são obrigatórios para liberar o pacote.")
    qa = validate_final_export(probe_metadata, expected_duration=expected_duration,
                               require_audio=audio_plan is not None)
    manifest = build_render_manifest(final_mp4, job_id=job_id, product_name=product_name,
                                     scene_ids=scene_ids, subtitle_srt=subtitle_srt)
    return final_mp4, {"qa": qa, "manifest": manifest}
