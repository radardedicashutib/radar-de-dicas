"""Bridge the queue's VideoModelAdapter contract to the local GPU runtime.

The bridge downloads the chosen product reference through the configured
SafeImageDownloader, then sends the bytes and scene prompt to LocalVideoRuntime.
It does not provide a model implementation; a local backend is still required.
"""
from __future__ import annotations

import hashlib
from typing import Protocol

from model_runtime import LocalVideoRuntime
from safe_download import SafeImageDownloader
from worker import ProductRequest, SceneRequest


class ImageDownloader(Protocol):
    def download(self, url: str): ...


class SceneRuntime(Protocol):
    @property
    def health(self): ...

    def generate_scene(self, scene, product, reference_image: bytes, *, seed=None) -> bytes: ...


class LocalVideoModelAdapter:
    """Concrete VideoModelAdapter bridge for the project's own GPU runtime."""

    def __init__(
        self,
        runtime: SceneRuntime,
        downloader: ImageDownloader,
        *,
        base_seed: int = 1000,
    ):
        if not isinstance(base_seed, int) or base_seed < 0:
            raise ValueError("Seed-base inválida.")
        self.runtime = runtime
        self.downloader = downloader
        self.base_seed = base_seed

    @property
    def ready(self) -> bool:
        return bool(self.runtime.health.ready)

    def generate_scene(self, scene: SceneRequest, product: ProductRequest) -> bytes:
        reference_url = scene.reference_image_url or product.image_url
        if not reference_url:
            raise ValueError("O produto precisa ter uma imagem de referência.")
        if not self.ready:
            raise RuntimeError("O modelo local não está pronto para gerar cenas.")
        downloaded = self.downloader.download(reference_url)
        if not downloaded.content:
            raise ValueError("A imagem de referência está vazia.")
        seed_material = (
            f"{self.base_seed}:{scene.prompt}:{scene.duration_seconds}:"
            f"{scene.reference_image_url or product.image_url or ''}"
        ).encode("utf-8")
        # Stable per-scene seeds avoid repeating the same latent noise for every
        # scene while keeping retries reproducible.
        seed = int.from_bytes(hashlib.sha256(seed_material).digest()[:4], "big") & 0x7FFFFFFF
        output = self.runtime.generate_scene(
            scene,
            product,
            downloaded.content,
            seed=seed,
        )
        if not isinstance(output, bytes) or not output:
            raise RuntimeError("O runtime local não retornou bytes de vídeo.")
        return output
