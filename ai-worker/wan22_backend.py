"""Wan2.2 TI2V-5B adapter boundary for project-controlled inference.

This module intentionally does not import Wan2.2, download weights, execute
shell commands, or provide a fake generator. The deployment installs the
official model code in an isolated environment and injects a callable that
performs one real image-to-video inference.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable


def _has_mp4_ftyp(data: bytes) -> bool:
    """Check the first ISO-BMFF box is a structurally plausible ftyp box."""
    if len(data) < 16 or data[4:8] != b"ftyp":
        return False
    box_size = int.from_bytes(data[:4], "big")
    header_size = 8
    if box_size == 1:
        if len(data) < 24:
            return False
        box_size = int.from_bytes(data[8:16], "big")
        header_size = 16
    elif box_size == 0:
        return False
    if box_size < header_size + 8 or box_size > len(data):
        return False
    brand_bytes = box_size - header_size
    return brand_bytes >= 8 and (brand_bytes - 8) % 4 == 0


class Wan22BackendError(RuntimeError):
    pass


class Wan22TI2V5BBackend:
    """Strict adapter from LocalVideoBackend to an installed Wan2.2 pipeline.

    The injected infer callable must invoke the official local TI2V pipeline
    and return encoded MP4 bytes. The adapter validates the runtime contract;
    it does not claim that a model is installed or ready merely because the
    callable was supplied.
    """

    def __init__(
        self,
        *,
        pipeline: Callable[..., bytes] | None,
        model_directory: str,
        device: str,
        name: str = "Wan2.2-TI2V-5B",
    ):
        self.model_directory = Path(model_directory).expanduser()
        self._device = str(device).strip()
        self.name = str(name).strip() or "Wan2.2-TI2V-5B"
        self.pipeline = pipeline

    @property
    def device(self) -> str:
        return self._device

    @property
    def ready(self) -> bool:
        return bool(
            self.pipeline is not None
            and self.model_directory.is_absolute()
            and self.model_directory.is_dir()
            and self._device
        )

    def generate_video(
        self,
        *,
        prompt: str,
        reference_image: bytes,
        duration_seconds: int,
        width: int,
        height: int,
        seed: int | None,
    ) -> bytes:
        if not self.ready:
            raise Wan22BackendError(
                "Wan2.2 local não está pronto: pipeline, diretório de pesos ou dispositivo ausente."
            )
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt de geração obrigatório.")
        if not isinstance(reference_image, bytes) or not reference_image:
            raise ValueError("Imagem de referência obrigatória.")
        if not isinstance(duration_seconds, int) or isinstance(duration_seconds, bool):
            raise ValueError("Duração inválida.")
        if not 2 <= duration_seconds <= 10:
            raise ValueError("A duração precisa ficar entre 2 e 10 segundos.")
        if width <= 0 or height <= width:
            raise ValueError("A resolução precisa ser vertical.")
        if seed is not None and (not isinstance(seed, int) or seed < 0):
            raise ValueError("Seed inválida.")

        try:
            output = self.pipeline(
                prompt=prompt,
                image=reference_image,
                duration_seconds=duration_seconds,
                width=width,
                height=height,
                seed=seed,
                model_directory=str(self.model_directory),
                device=self._device,
            )
        except Exception as exc:
            raise Wan22BackendError(
                f"A inferência local Wan2.2 falhou ({type(exc).__name__})."
            ) from None
        if not isinstance(output, bytes) or not _has_mp4_ftyp(output):
            raise Wan22BackendError("Wan2.2 não retornou um MP4 reconhecível.")
        return output
