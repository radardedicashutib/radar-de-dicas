"""Acceptance check for a real locally installed image-to-video backend.

This commandable library helper performs one real inference only when an
operator injects an already configured local adapter and a local reference
image. It never downloads model weights or contacts a hosted generation API.
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from ffprobe_validator import FFprobeValidator
from worker import ProductRequest, SceneRequest


class LocalSceneAdapter(Protocol):
    @property
    def ready(self) -> bool: ...

    def generate_scene(
        self,
        scene: SceneRequest,
        product: ProductRequest,
        reference_image: bytes,
        *,
        seed: int | None = None,
    ) -> bytes: ...


@dataclass(frozen=True)
class AcceptanceReport:
    passed: bool
    backend_ready: bool
    elapsed_seconds: float
    output_bytes: int
    sha256: str
    codec: str
    width: int
    height: int
    duration_seconds: float
    errors: tuple[str, ...]


def run_backend_acceptance(
    adapter: LocalSceneAdapter,
    *,
    image_path: str,
    prompt: str,
    duration_seconds: int = 4,
    validator: FFprobeValidator | None = None,
    seed: int = 2026,
) -> AcceptanceReport:
    """Run one real scene and verify the encoded output before acceptance."""
    image = Path(image_path).expanduser()
    if not image.is_absolute() or not image.is_file():
        raise ValueError("Informe o caminho absoluto de uma imagem local existente.")
    if not 2 <= duration_seconds <= 10:
        raise ValueError("A duração do teste deve ficar entre 2 e 10 segundos.")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 2400:
        raise ValueError("O prompt de teste está vazio ou excede o limite.")
    if not adapter.ready:
        return AcceptanceReport(
            False, False, 0.0, 0, "", "", 0, 0, 0.0,
            ("O backend local ainda não está pronto.",),
        )

    reference = image.read_bytes()
    if not reference:
        raise ValueError("A imagem local está vazia.")
    scene = SceneRequest(prompt=prompt, duration_seconds=duration_seconds)
    product = ProductRequest(name="Produto de teste", image_url=None)
    started = time.monotonic()
    output = adapter.generate_scene(scene, product, reference, seed=seed)
    elapsed = time.monotonic() - started
    if not isinstance(output, bytes) or not output:
        return AcceptanceReport(
            False, True, elapsed, 0, "", "", 0, 0, 0.0,
            ("O backend não retornou bytes de vídeo.",),
        )

    media_validator = validator or FFprobeValidator()
    try:
        metadata = media_validator.validate(
            output, min_duration=max(0.5, duration_seconds - 1.5),
            max_duration=duration_seconds + 2.0,
        )
    except Exception as exc:
        return AcceptanceReport(
            False, True, elapsed, len(output), hashlib.sha256(output).hexdigest(),
            "", 0, 0, 0.0, (f"Validação de mídia falhou: {type(exc).__name__}",),
        )

    return AcceptanceReport(
        True, True, elapsed, len(output), hashlib.sha256(output).hexdigest(),
        metadata["codec"], metadata["width"], metadata["height"],
        metadata["duration_seconds"], (),
    )
