"""Small in-memory queue contract for local worker development.

Production must replace this with a durable queue/database and authenticated API.
This module is not a multi-process or production queue.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from threading import Lock
from time import time
from uuid import uuid4


class JobStatus(str, Enum):
    QUEUED = "queued"
    PREPARING = "preparing"
    GENERATING = "generating"
    COMPOSITING = "compositing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


ACTIVE = {JobStatus.QUEUED, JobStatus.PREPARING, JobStatus.GENERATING, JobStatus.COMPOSITING}
TERMINAL = {JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED}


@dataclass
class VideoJob:
    owner_id: str
    payload: dict
    job_id: str = field(default_factory=lambda: str(uuid4()))
    status: JobStatus = JobStatus.QUEUED
    progress: int = 0
    message: str = "Na fila, aguardando processamento."
    created_at: float = field(default_factory=time)
    updated_at: float = field(default_factory=time)
    result_key: str | None = None
    error_code: str | None = None


class JobQueue:
    """Thread-safe in-memory reference; do not use as production persistence."""

    def __init__(self, max_active_per_owner: int = 2):
        if max_active_per_owner < 1:
            raise ValueError("O limite por usuário deve ser positivo.")
        self.max_active_per_owner = max_active_per_owner
        self._jobs: dict[str, VideoJob] = {}
        self._lock = Lock()

    def submit(self, owner_id: str, payload: dict) -> VideoJob:
        if not owner_id or not owner_id.strip():
            raise ValueError("Usuário autenticado obrigatório.")
        if not isinstance(payload, dict):
            raise ValueError("Pedido inválido.")
        with self._lock:
            active = sum(
                1 for job in self._jobs.values()
                if job.owner_id == owner_id and job.status in ACTIVE
            )
            if active >= self.max_active_per_owner:
                raise QueueLimitReached("Você já possui trabalhos aguardando ou em execução.")
            job = VideoJob(owner_id=owner_id, payload=payload.copy())
            self._jobs[job.job_id] = job
            return job

    def get_for_owner(self, job_id: str, owner_id: str) -> VideoJob:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None or job.owner_id != owner_id:
                raise JobNotFound("Trabalho não encontrado.")
            return job

    def cancel(self, job_id: str, owner_id: str) -> VideoJob:
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None or job.owner_id != owner_id:
                raise JobNotFound("Trabalho não encontrado.")
            if job.status in TERMINAL:
                return job
            job.status = JobStatus.CANCELLED
            job.message = "Geração cancelada pelo usuário."
            job.updated_at = time()
            return job

    def update_status(
        self, job_id: str, status: JobStatus, progress: int, message: str
    ) -> VideoJob:
        if not 0 <= progress <= 100:
            raise ValueError("Progresso deve estar entre 0 e 100.")
        with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                raise JobNotFound("Trabalho não encontrado.")
            if job.status in TERMINAL:
                raise InvalidJobTransition("Trabalhos concluídos não podem mudar de estado.")
            if status == JobStatus.COMPLETED and progress != 100:
                raise InvalidJobTransition("Trabalho concluído precisa estar em 100%.")
            job.status = status
            job.progress = progress
            job.message = message[:240]
            job.updated_at = time()
            return job


class QueueLimitReached(RuntimeError):
    pass


class JobNotFound(RuntimeError):
    pass


class InvalidJobTransition(RuntimeError):
    pass
