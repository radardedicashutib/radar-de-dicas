"""Local-only runtime boundary for real video-scene inference.

This module deliberately never downloads weights and never calls a hosted API.
A concrete backend must be installed on the project's GPU machine and supplied
as a Python object implementing LocalVideoBackend.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from worker import ProductRequest, SceneRequest


@dataclass(frozen=True)
class RuntimeHealth:
    ready: bool
    backend_name: str
    device: str
    model_path: str
    reason: str = ""


class LocalVideoBackend(Protocol):
    """Concrete implementation wraps a locally installed video model."""

    @property
    def device(self) -> str: ...

    def generate_video(
        self,
        *,
        prompt: str,
        reference_image: bytes,
        duration_seconds: int,
        width: int,
        height: int,
        seed: int | None,
    ) -> bytes: ...


class LocalModelNotReady(RuntimeError):
    pass


class LocalVideoRuntime:
    """Runs one scene through a project-controlled, local model backend."""

    def __init__(
        self,
        *,
        backend: LocalVideoBackend | None,
        model_path: str,
        backend_name: str,
    ):
        self.backend = backend
        self.model_path = Path(model_path).expanduser()
        self.backend_name = backend_name.strip() or "unconfigured"
        self._health = self._inspect()

    def _inspect(self) -> RuntimeHealth:
        if self.backend is None:
            return RuntimeHealth(
                False, self.backend_name, "none", str(self.model_path),
                "Nenhum backend local foi instalado.",
            )
        if not self.model_path.is_absolute():
            return RuntimeHealth(
                False, self.backend_name, "unknown", str(self.model_path),
                "O caminho do modelo precisa ser absoluto.",
            )
        if not self.model_path.exists() or not self.model_path.is_dir():
            return RuntimeHealth(
                False, self.backend_name, "unknown", str(self.model_path),
                "Diretório local do modelo não encontrado.",
            )
        backend_ready = getattr(self.backend, "ready", True)
        if not backend_ready:
            return RuntimeHealth(
                False, self.backend_name, "unknown", str(self.model_path),
                "O backend local informou que ainda não está pronto.",
            )
        device = str(self.backend.device).strip()
        if not device:
            return RuntimeHealth(
                False, self.backend_name, "unknown", str(self.model_path),
                "O backend não informou o dispositivo de execução.",
            )
        return RuntimeHealth(True, self.backend_name, device, str(self.model_path))

    def refresh_health(self) -> RuntimeHealth:
        """Re-check the local backend and model directory after startup changes."""
        self._health = self._inspect()
        return self._health

    @property
    def health(self) -> RuntimeHealth:
        return self.refresh_health()

    @property
    def ready(self) -> bool:
        """Report current readiness instead of a stale startup snapshot."""
        return self.refresh_health().ready

    def generate_scene(
        self,
        scene: SceneRequest,
        product: ProductRequest,
        reference_image: bytes,
        *,
        seed: int | None = None,
    ) -> bytes:
        health = self.refresh_health()
        if not health.ready or self.backend is None:
            raise LocalModelNotReady(health.reason)
        if not isinstance(reference_image, bytes) or not reference_image:
            raise ValueError("A cena precisa da imagem real de referência do produto.")
        if not isinstance(scene.prompt, str) or not scene.prompt.strip():
            raise ValueError("A descrição da cena é obrigatória.")
        if not 2 <= scene.duration_seconds <= 10:
            raise ValueError("A duração da cena deve ficar entre 2 e 10 segundos.")
        if seed is not None and (not isinstance(seed, int) or seed < 0):
            raise ValueError("Seed inválida.")
        # 9:16 at 576x1024 is a conservative interface default, not a promise
        # that any particular model supports it. Backend must validate support.
        output = self.backend.generate_video(
            prompt=scene.prompt,
            reference_image=reference_image,
            duration_seconds=scene.duration_seconds,
            width=576,
            height=1024,
            seed=seed,
        )
        if not isinstance(output, bytes) or not output:
            raise RuntimeError("O modelo local não retornou um vídeo válido.")
        return output
