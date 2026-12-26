"""Validate generated MP4 streams with local ffprobe before publishing."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


class MediaValidationError(RuntimeError):
    pass


class FFprobeValidator:
    def __init__(
        self,
        ffprobe_path: str = "ffprobe",
        *,
        timeout_seconds: int = 30,
        expected_width: int = 576,
        expected_height: int = 1024,
        max_bytes: int = 200 * 1024 * 1024,
    ):
        if not ffprobe_path or not ffprobe_path.strip():
            raise ValueError("Caminho do ffprobe inválido.")
        if not 1 <= timeout_seconds <= 300:
            raise ValueError("Timeout do ffprobe inválido.")
        if expected_width < 1 or expected_height < 1:
            raise ValueError("Dimensões esperadas inválidas.")
        if max_bytes < 12:
            raise ValueError("Limite de arquivo inválido.")
        self.ffprobe_path = ffprobe_path
        self.timeout_seconds = timeout_seconds
        self.expected_width = expected_width
        self.expected_height = expected_height
        self.max_bytes = max_bytes

    def validate(self, mp4_bytes: bytes, *, min_duration: float = 0.5,
                 max_duration: float = 180.0) -> dict:
        if not isinstance(mp4_bytes, bytes) or len(mp4_bytes) < 12:
            raise MediaValidationError("O vídeo está vazio ou não é MP4.")
        if mp4_bytes[4:8] != b"ftyp":
            raise MediaValidationError("A assinatura do arquivo não é MP4.")
        if len(mp4_bytes) > self.max_bytes:
            raise MediaValidationError("O MP4 excede o limite permitido.")
        if min_duration <= 0 or max_duration < min_duration:
            raise ValueError("Faixa de duração inválida.")

        with tempfile.TemporaryDirectory(prefix="robo-probe-") as directory:
            path = Path(directory) / "candidate.mp4"
            path.write_bytes(mp4_bytes)
            command = [
                self.ffprobe_path, "-v", "error", "-show_entries",
                "format=duration:stream=codec_type,codec_name,width,height,avg_frame_rate",
                "-of", "json", str(path),
            ]
            try:
                result = subprocess.run(
                    command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL, timeout=self.timeout_seconds,
                    check=False, cwd=directory,
                    env={**os.environ, "LC_ALL": "C"},
                )
            except FileNotFoundError:
                raise MediaValidationError("FFprobe não está instalado no worker.") from None
            except subprocess.TimeoutExpired:
                raise MediaValidationError("A validação do vídeo excedeu o tempo limite.") from None
            except OSError as exc:
                raise MediaValidationError(
                    f"Não foi possível executar FFprobe ({type(exc).__name__})."
                ) from None

        if result.returncode != 0:
            raise MediaValidationError("FFprobe não conseguiu ler o MP4.")
        try:
            metadata = json.loads(result.stdout.decode("utf-8"))
            streams = metadata["streams"]
            video = [item for item in streams if item.get("codec_type") == "video"]
            duration = float(metadata["format"]["duration"])
        except (UnicodeDecodeError, ValueError, TypeError, KeyError):
            raise MediaValidationError("Metadados de vídeo incompletos ou inválidos.") from None

        if len(video) != 1:
            raise MediaValidationError("O MP4 precisa conter exatamente uma faixa de vídeo.")
        stream = video[0]
        if stream.get("codec_name") != "h264":
            raise MediaValidationError("A faixa de vídeo precisa usar H.264.")
        if stream.get("width") != self.expected_width or stream.get("height") != self.expected_height:
            raise MediaValidationError("A resolução do vídeo não corresponde ao formato vertical esperado.")
        if not min_duration <= duration <= max_duration:
            raise MediaValidationError("A duração do vídeo está fora do limite permitido.")
        return {
            "codec": "h264",
            "width": self.expected_width,
            "height": self.expected_height,
            "duration_seconds": duration,
            "size_bytes": len(mp4_bytes),
        }
