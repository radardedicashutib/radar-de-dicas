"""Strict local MP4 acceptance check using FFprobe; never fabricates a pass."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


class Mp4AcceptanceError(RuntimeError):
    pass


def validate_real_mp4(path, *, minimum_frames=2, expected_width=None, expected_height=None):
    target = Path(path).expanduser().resolve()
    if not target.is_file() or target.stat().st_size <= 0:
        raise Mp4AcceptanceError("arquivo MP4 ausente ou vazio.")
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise Mp4AcceptanceError("FFprobe não está instalado localmente.")
    command = [
        ffprobe, "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=codec_name,width,height,nb_frames,avg_frame_rate",
        "-show_entries", "format=duration,size", "-of", "json", str(target),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    if result.returncode:
        raise Mp4AcceptanceError("FFprobe não conseguiu ler o arquivo MP4.")
    try:
        payload = json.loads(result.stdout)
        streams = payload.get("streams", [])
        video = streams[0]
        width, height = int(video["width"]), int(video["height"])
        duration = float(payload["format"]["duration"])
        size = int(payload["format"]["size"])
        frame_text = video.get("nb_frames")
        frames = int(frame_text) if frame_text not in (None, "N/A") else None
    except (ValueError, TypeError, KeyError, IndexError, json.JSONDecodeError) as exc:
        raise Mp4AcceptanceError("metadados de vídeo incompletos ou inválidos.") from exc
    if duration <= 0 or size <= 0:
        raise Mp4AcceptanceError("duração/tamanho do vídeo inválido.")
    if frames is not None and frames < minimum_frames:
        raise Mp4AcceptanceError("quantidade de quadros abaixo do mínimo.")
    if expected_width is not None and width != expected_width:
        raise Mp4AcceptanceError("largura do MP4 diferente da solicitada.")
    if expected_height is not None and height != expected_height:
        raise Mp4AcceptanceError("altura do MP4 diferente da solicitada.")
    return {
        "valid": True, "path": str(target), "width": width, "height": height,
        "duration_seconds": duration, "frames": frames, "bytes": size,
        "codec": video.get("codec_name"), "verified_by": "local-ffprobe",
    }
