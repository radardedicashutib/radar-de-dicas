"""Orchestration contract for one durable AI-video generation event."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence

from result_storage import BUCKET, MAX_RESULT_BYTES, StoredObject, result_key


@dataclass(frozen=True)
class JobRecord:
    job_id: str
    owner_id: str
    status: str
    payload: dict


@dataclass(frozen=True)
class ClaimedEvent:
    event_id: str
    job_id: str
    worker_id: str


class JobRepository(Protocol):
    def get_job(self, job_id: str) -> JobRecord | None: ...
    def mark_generating(self, job_id: str) -> None: ...
    def mark_completed(self, job_id: str, storage_key: str) -> None: ...
    def mark_cancelled(self, job_id: str) -> None: ...


class SceneGenerator(Protocol):
    def generate_scenes(self, payload: dict) -> Sequence[bytes]: ...


class Mp4Composer(Protocol):
    def compose(self, scene_videos: Sequence[bytes], payload: dict) -> bytes: ...


class MediaValidator(Protocol):
    def validate(self, mp4_bytes: bytes, **kwargs) -> dict: ...


class ResultUploader(Protocol):
    def upload(self, bucket: str, key: str, content: bytes, content_type: str) -> None: ...
    def head(self, bucket: str, key: str) -> StoredObject | None: ...


class OutboxController(Protocol):
    def acknowledge(self, event_id: str, worker_id: str) -> bool: ...
    def retry(self, event_id: str, worker_id: str, error: str) -> str: ...


class PipelineError(RuntimeError):
    pass


class InvalidMp4(PipelineError):
    pass


class JobCancelled(PipelineError):
    pass


def validate_mp4_bytes(content: bytes) -> None:
    """Cheap size/signature guard; full stream validation is mandatory below."""
    if not isinstance(content, bytes) or len(content) < 12:
        raise InvalidMp4("O arquivo de vídeo está vazio ou incompleto.")
    if len(content) > MAX_RESULT_BYTES:
        raise InvalidMp4("O vídeo excede o limite de 200 MB.")
    if content[4:8] != b"ftyp":
        raise InvalidMp4("O resultado não possui uma assinatura MP4 reconhecida.")


class VideoJobPipeline:
    def __init__(
        self,
        jobs: JobRepository,
        generator: SceneGenerator,
        composer: Mp4Composer,
        media_validator: MediaValidator,
        storage: ResultUploader,
        outbox: OutboxController,
    ):
        self.jobs = jobs
        self.generator = generator
        self.composer = composer
        self.media_validator = media_validator
        self.storage = storage
        self.outbox = outbox

    def process(self, event: ClaimedEvent) -> str:
        """Process one claimed event and return a safe outcome label."""
        try:
            job = self.jobs.get_job(event.job_id)
            if job is None:
                raise PipelineError("Trabalho não encontrado.")
            if job.status == "cancelled":
                # Cancellation is already persisted by the API. Do not try to
                # transition it again: that update intentionally excludes the
                # terminal state and would cause an endless retry/dead-letter.
                return self._ack(event)
            if job.status in {"completed", "failed"}:
                return self._ack(event)
            if job.status not in {"queued", "preparing", "generating", "compositing"}:
                raise PipelineError("Estado do trabalho não permitido.")

            key = result_key(job.owner_id, job.job_id)
            self.jobs.mark_generating(job.job_id)
            scenes = self.generator.generate_scenes(job.payload)
            if not scenes or any(not isinstance(item, bytes) or not item for item in scenes):
                raise PipelineError("O modelo não retornou cenas válidas.")

            mp4 = self.composer.compose(scenes, job.payload)
            validate_mp4_bytes(mp4)
            # A valid MP4 signature alone is insufficient: ffprobe must confirm
            # the actual video stream, H.264 codec, portrait dimensions and duration.
            self.media_validator.validate(mp4)
            self.storage.upload(BUCKET, key, mp4, "video/mp4")

            stored = self.storage.head(BUCKET, key)
            if stored is None or stored.key != key:
                raise PipelineError("O MP4 não foi confirmado no armazenamento.")
            if stored.content_type.lower().split(";", 1)[0].strip() != "video/mp4":
                raise PipelineError("O armazenamento confirmou um tipo de arquivo incorreto.")
            if stored.size_bytes != len(mp4) or stored.size_bytes > MAX_RESULT_BYTES:
                raise PipelineError("O tamanho do MP4 armazenado não confere.")

            self.jobs.mark_completed(job.job_id, key)
            return self._ack(event)
        except JobCancelled:
            self.jobs.mark_cancelled(event.job_id)
            return self._ack(event)
        except Exception as exc:
            outcome = self.outbox.retry(event.event_id, event.worker_id, type(exc).__name__)
            return outcome

    def _ack(self, event: ClaimedEvent) -> str:
        if not self.outbox.acknowledge(event.event_id, event.worker_id):
            raise PipelineError("O worker perdeu o lease antes da confirmação.")
        return "acknowledged"
