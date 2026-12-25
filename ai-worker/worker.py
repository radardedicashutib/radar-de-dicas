"""Interfaces and validation for the first-party video generation worker.

This module deliberately does not fake video generation. A real model adapter
must be installed and explicitly enabled before the worker can accept jobs.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence
from urllib.parse import urlparse


ALLOWED_STYLES = {"UGC", "POV", "Review", "Unboxing", "Viral", "Ads", "Vendas", "Apresentador"}
MAX_SCENES = 8
MAX_SCENE_SECONDS = 10
MIN_SCENE_SECONDS = 2


@dataclass(frozen=True)
class SceneRequest:
    prompt: str
    duration_seconds: int
    reference_image_url: str | None = None


@dataclass(frozen=True)
class ProductRequest:
    name: str
    image_url: str | None
    notes: str = ""


@dataclass(frozen=True)
class VideoJobRequest:
    product: ProductRequest
    style: str
    format: str
    scenes: Sequence[SceneRequest]


def _validate_reference_url(value: str | None) -> None:
    if value is None:
        return
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("A imagem de referência deve usar uma URL HTTPS válida.")
    if parsed.username or parsed.password:
        raise ValueError("A URL da imagem não pode conter credenciais.")
    # Private-network and allowlist checks must be repeated after DNS resolution
    # by the deployment's downloader to prevent SSRF and DNS-rebinding attacks.


def validate_job_request(job: VideoJobRequest) -> None:
    if not job.product.name.strip():
        raise ValueError("O nome do produto é obrigatório.")
    if job.format != "9:16":
        raise ValueError("Nesta versão, o formato aceito é 9:16.")
    if job.style not in ALLOWED_STYLES:
        raise ValueError("Estilo de vídeo não permitido.")
    if not 1 <= len(job.scenes) <= MAX_SCENES:
        raise ValueError("O trabalho deve conter de 1 a 8 cenas.")
    _validate_reference_url(job.product.image_url)
    for scene in job.scenes:
        if not scene.prompt.strip():
            raise ValueError("Toda cena precisa de uma descrição.")
        if not MIN_SCENE_SECONDS <= scene.duration_seconds <= MAX_SCENE_SECONDS:
            raise ValueError("Cada cena deve durar de 2 a 10 segundos.")
        _validate_reference_url(scene.reference_image_url)


class VideoModelAdapter(Protocol):
    """Interface to a model running on infrastructure controlled by the project."""

    def generate_scene(self, scene: SceneRequest, product: ProductRequest) -> bytes:
        """Return encoded scene video bytes; implementation must enforce model limits."""
        ...


class ModelNotConfigured(RuntimeError):
    pass


class GenerationWorker:
    def __init__(self, adapter: VideoModelAdapter | None = None):
        self.adapter = adapter

    @property
    def ready(self) -> bool:
        return self.adapter is not None

    def generate(self, job: VideoJobRequest) -> list[bytes]:
        validate_job_request(job)
        if self.adapter is None:
            raise ModelNotConfigured(
                "Nenhum modelo generativo foi instalado neste worker. "
                "A geração real está desabilitada até configurar o modelo próprio."
            )
        return [
            self.adapter.generate_scene(scene, job.product)
            for scene in job.scenes
        ]
