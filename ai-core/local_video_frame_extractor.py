"""Safe local FFmpeg frame extraction for an explicit sampling plan.

Uses only a locally installed ffmpeg executable. No network, model, upload, or
automatic dataset-consent assumptions are involved.
"""
from __future__ import annotations

from pathlib import Path
import math
import subprocess


def build_ffmpeg_extract_command(*, ffmpeg, source_path, output_pattern, frame_indices):
    if not isinstance(ffmpeg, str) or not ffmpeg.strip():
        raise ValueError("ffmpeg executável obrigatório.")
    source = Path(source_path)
    output = Path(output_pattern)
    if not source.is_file():
        raise ValueError("arquivo de vídeo de origem não encontrado.")
    if "%06d" not in str(output):
        raise ValueError("output_pattern precisa conter %06d para numerar quadros.")
    if not isinstance(frame_indices, (list, tuple)) or not frame_indices:
        raise ValueError("frame_indices precisa ser uma sequência não vazia.")
    if any(not isinstance(i, int) or isinstance(i, bool) or i < 0 for i in frame_indices):
        raise ValueError("índices de quadro inválidos.")
    if list(frame_indices) != sorted(set(frame_indices)):
        raise ValueError("índices precisam ser únicos e crescentes.")
    expression = "+".join(f"eq(n\\,{i})" for i in frame_indices)
    return [
        ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-i", str(source),
        "-vf", f"select='{expression}'", "-vsync", "0", "-frames:v", str(len(frame_indices)),
        "-start_number", "0", str(output),
    ]


def extract_sampled_frames(*, ffmpeg, source_path, output_pattern, frame_indices, timeout_seconds=120):
    if (not isinstance(timeout_seconds, (int, float)) or isinstance(timeout_seconds, bool)
            or not math.isfinite(float(timeout_seconds)) or timeout_seconds <= 0):
        raise ValueError("timeout_seconds precisa ser positivo.")
    command = build_ffmpeg_extract_command(
        ffmpeg=ffmpeg, source_path=source_path,
        output_pattern=output_pattern, frame_indices=frame_indices,
    )
    output = Path(output_pattern)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                timeout=float(timeout_seconds), check=False)
    except FileNotFoundError as exc:
        raise RuntimeError("FFmpeg local não encontrado; instale-o no computador de execução.") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Extração local excedeu o tempo limite.") from exc
    if result.returncode != 0:
        raise RuntimeError("FFmpeg não conseguiu extrair os quadros: " + (result.stderr or "")[-1000:])
    files = [output.with_name(output.name.replace("%06d", f"{i:06d}"))
             for i in range(len(frame_indices))]
    missing = [str(path) for path in files if not path.is_file() or path.stat().st_size == 0]
    if missing:
        raise RuntimeError("Extração incompleta; quadros ausentes ou vazios: " + ", ".join(missing[:5]))
    return tuple(str(path) for path in files)
