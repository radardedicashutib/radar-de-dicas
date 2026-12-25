"""Private MP4 result validation and delivery contracts.

This module deliberately contains no Supabase credentials or SDK calls. A trusted
backend adapter must implement the storage protocol and enforce job ownership
against the database before issuing a signed URL.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID
from urllib.parse import urlparse


BUCKET = "ai-video-results"
MAX_RESULT_BYTES = 200 * 1024 * 1024
SIGNED_URL_TTL_SECONDS = 10 * 60


@dataclass(frozen=True)
class StoredObject:
    key: str
    content_type: str
    size_bytes: int


class PrivateVideoStorage(Protocol):
    def head(self, bucket: str, key: str) -> StoredObject | None:
        """Return trusted object metadata, or None when the object is absent."""
        ...

    def create_signed_url(self, bucket: str, key: str, expires_in: int) -> str:
        """Create a short-lived signed URL for a private object."""
        ...


def result_key(user_id: str, job_id: str) -> str:
    """Build the only accepted final-object key for a user/job pair."""
    try:
        owner = str(UUID(user_id))
        job = str(UUID(job_id))
    except (TypeError, ValueError, AttributeError) as exc:
        raise ValueError("Identificadores de usuário ou trabalho inválidos.") from exc
    return f"{owner}/{job}/final.mp4"


def validate_stored_result(obj: StoredObject | None, expected_key: str) -> StoredObject:
    if obj is None:
        raise ValueError("O arquivo MP4 ainda não está disponível no armazenamento.")
    if obj.key != expected_key:
        raise ValueError("O caminho armazenado não corresponde ao trabalho solicitado.")
    if obj.content_type.lower().split(";", 1)[0].strip() != "video/mp4":
        raise ValueError("O arquivo armazenado não é um MP4 válido.")
    if not 1 <= obj.size_bytes <= MAX_RESULT_BYTES:
        raise ValueError("O tamanho do MP4 está fora do limite permitido.")
    return obj


def issue_result_download(
    storage: PrivateVideoStorage,
    *,
    authenticated_user_id: str,
    job_owner_id: str,
    job_id: str,
) -> str:
    """Return a short-lived link only after checking ownership and object metadata."""
    try:
        authenticated_owner = str(UUID(authenticated_user_id))
        recorded_owner = str(UUID(job_owner_id))
    except (TypeError, ValueError, AttributeError) as exc:
        raise PermissionError("Sessão ou proprietário do trabalho inválido.") from exc
    if authenticated_owner != recorded_owner:
        raise PermissionError("Você não tem acesso a este vídeo.")

    key = result_key(recorded_owner, job_id)
    obj = validate_stored_result(storage.head(BUCKET, key), key)
    url = storage.create_signed_url(BUCKET, key, SIGNED_URL_TTL_SECONDS)
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("O armazenamento não retornou um link HTTPS válido.")
    return url
