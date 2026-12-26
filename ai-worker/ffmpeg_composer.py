"""Local FFmpeg compositor for model-generated scene clips.

This module only assembles videos produced by a real local model backend. It
does not synthesize scenes, use a hosted rendering API, or add product claims.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Sequence


MAX_OUTPUT_BYTES = 200 * 1024 * 1024
MAX_SCENES = 8


class CompositionError(RuntimeError):
    pass


class FFmpegSceneComposer:
    def __init__(
        self,
        ffmpeg_path: str = "ffmpeg",
        *,
        timeout_seconds: int = 600,
        max_output_bytes: int = MAX_OUTPUT_BYTES,
    ):
        if not ffmpeg_path or not ffmpeg_path.strip():
            raise ValueError("Caminho do FFmpeg inválido.")
        if not 10 <= timeout_seconds <= 3600:
            raise ValueError("Timeout de composição inválido.")
        if not 1024 <= max_output_bytes <= MAX_OUTPUT_BYTES:
            raise ValueError("Limite de saída inválido.")
        self.ffmpeg_path = ffmpeg_path
        self.timeout_seconds = timeout_seconds
        self.max_output_bytes = max_output_bytes

    @staticmethod
    def _validate_scene_bytes(scene_videos: Sequence[bytes]) -> None:
        if not 1 <= len(scene_videos) <= MAX_SCENES:
            raise ValueError("A composição aceita de 1 a 8 cenas.")
        for item in scene_videos:
            if not isinstance(item, bytes) or len(item) < 12 or item[4:8] != b"ftyp":
                raise ValueError("Cada cena precisa ser um arquivo MP4 válido.")

    def compose(self, scene_videos: Sequence[bytes], payload: dict) -> bytes:
        self._validate_scene_bytes(scene_videos)
        with tempfile.TemporaryDirectory(prefix="robo-video-") as directory:
            root = Path(directory)
            clip_paths = []
            for index, clip in enumerate(scene_videos):
                path = root / f"scene-{index:02d}.mp4"
                path.write_bytes(clip)
                clip_paths.append(path)

            # Concat demuxer: all clips are normalized to the same vertical
            # canvas, frame rate and H.264 profile before concatenation.
            normalized = []
            for index, source in enumerate(clip_paths):
                target = root / f"normalized-{index:02d}.mp4"
                command = [
                    self.ffmpeg_path, "-nostdin", "-hide_banner", "-loglevel", "error",
                    "-y", "-i", str(source),
                    "-vf", "scale=576:1024:force_original_aspect_ratio=decrease,"
                           "pad=576:1024:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                    "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target),
                ]
                self._run(command, target)
                normalized.append(target)

            concat_list = root / "concat.txt"
            lines = [f"file '{path.name}'" for path in normalized]
            concat_list.write_text("\n".join(lines) + "\n", encoding="utf-8")
            output = root / "final.mp4"
            command = [
                self.ffmpeg_path, "-nostdin", "-hide_banner", "-loglevel", "error",
                "-y", "-f", "concat", "-safe", "1", "-i", str(concat_list),
                "-c", "copy", "-movflags", "+faststart", str(output),
            ]
            self._run(command, output)
            if not output.is_file():
                raise CompositionError("O FFmpeg não criou o MP4 final.")
            size = output.stat().st_size
            if size < 12 or size > self.max_output_bytes:
                raise CompositionError("O MP4 final está vazio ou excede 200 MB.")
            content = output.read_bytes()
            if content[4:8] != b"ftyp":
                raise CompositionError("O resultado final não possui assinatura MP4.")
            return content

    def _run(self, command: list[str], expected_output: Path) -> None:
        try:
            result = subprocess.run(
                command,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                timeout=self.timeout_seconds,
                check=False,
                cwd=str(expected_output.parent),
                env={**os.environ, "LC_ALL": "C"},
            )
        except FileNotFoundError:
            raise CompositionError("FFmpeg não está instalado no worker.") from None
        except subprocess.TimeoutExpired:
            raise CompositionError("A composição excedeu o tempo limite.") from None
        except OSError as exc:
            raise CompositionError(
                f"Não foi possível executar FFmpeg ({type(exc).__name__})."
            ) from None
        if result.returncode != 0:
            # Do not forward raw stderr: it can contain local paths or input data.
            raise CompositionError(f"FFmpeg falhou com código {result.returncode}.")
        if not expected_output.is_file():
            raise CompositionError("FFmpeg terminou sem criar o arquivo esperado.")
