"""First-party video worker contracts, validation and capacity estimates.

No model runtime is bundled or enabled here. Estimates are planning aids only;
actual GPU compatibility must be measured with the selected model and settings.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence
from urllib.parse import urlparse


ALLOWED_STYLES = {"UGC", "POV", "Review", "Unboxing", "Viral", "Ads", "Vendas", "Apresentador"}
MAX_SCENES = 8
MAX_SCENE_SECONDS = 10
MIN_SCENE_SECONDS = 2
MAX_PROMPT_CHARS = 2400
MAX_PRODUCT_NAME_CHARS = 180
MAX_NOTES_CHARS = 1200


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
    # A real downloader must resolve DNS and block private/reserved IP ranges,
    # re-check every redirect and enforce a strict hostname allowlist.


def validate_job_request(job: VideoJobRequest) -> None:
    if not isinstance(job.product.name, str) or not job.product.name.strip():
        raise ValueError("O nome do produto é obrigatório.")
    if len(job.product.name) > MAX_PRODUCT_NAME_CHARS:
        raise ValueError("O nome do produto excede o limite permitido.")
    if len(job.product.notes) > MAX_NOTES_CHARS:
        raise ValueError("As observações excedem o limite permitido.")
    if job.format != "9:16":
        raise ValueError("Nesta versão, o formato aceito é 9:16.")
    if job.style not in ALLOWED_STYLES:
        raise ValueError("Estilo de vídeo não permitido.")
    if not 1 <= len(job.scenes) <= MAX_SCENES:
        raise ValueError("O trabalho deve conter de 1 a 8 cenas.")
    _validate_reference_url(job.product.image_url)
    for scene in job.scenes:
        if not isinstance(scene.prompt, str) or not scene.prompt.strip():
            raise ValueError("Toda cena precisa de uma descrição.")
        if len(scene.prompt) > MAX_PROMPT_CHARS:
            raise ValueError("A descrição da cena excede o limite permitido.")
        if not MIN_SCENE_SECONDS <= scene.duration_seconds <= MAX_SCENE_SECONDS:
            raise ValueError("Cada cena deve durar de 2 a 10 segundos.")
        _validate_reference_url(scene.reference_image_url)


@dataclass(frozen=True)
class GpuCapacityProfile:
    """Planning envelope; not a model compatibility guarantee."""

    label: str
    vram_gb: int
    intended_use: str
    caveat: str


GPU_PLANNING_PROFILES = (
    GpuCapacityProfile(
        "Desenvolvimento/validação",
        16,
        "Testes de API, fila, compositor e modelos muito compactos/quantizados.",
        "Não presumir que gere vídeo realista em 720p; depende do modelo e offload.",
    ),
    GpuCapacityProfile(
        "Experimentação generativa",
        24,
        "Avaliar modelos compactos e quantizados com resolução/duração limitadas.",
        "Pode exigir offload para RAM e terá limites de velocidade e qualidade.",
    ),
    GpuCapacityProfile(
        "Inferência de maior porte",
        48,
        "Mais margem para resolução, duração e modelos de vídeo maiores.",
        "Ainda não garante compatibilidade; validar com benchmark do checkpoint escolhido.",
    ),
    GpuCapacityProfile(
        "Infraestrutura de alta memória",
        80,
        "Avaliar modelos grandes e reduzir offload/limitações de memória.",
        "Custo, energia, refrigeração e throughput precisam ser medidos.",
    ),
)


class VideoModelAdapter(Protocol):
    """Interface to a model running on infrastructure controlled by the project."""

    @property
    def ready(self) -> bool: ...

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
        if self.adapter is None:
            return False
        # Older/test adapters without a readiness flag are considered configured;
        # local GPU adapters expose the real runtime readiness explicitly.
        return bool(getattr(self.adapter, "ready", True))

    def generate(self, job: VideoJobRequest) -> list[bytes]:
        validate_job_request(job)
        if not self.ready:
            raise ModelNotConfigured(
                "Nenhum modelo generativo foi instalado neste worker. "
                "A geração real está desabilitada até configurar o modelo próprio."
            )
        return [
            self.adapter.generate_scene(scene, job.product)
            for scene in job.scenes
        ]
