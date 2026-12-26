"""Supabase PostgREST adapter for durable AI video jobs and outbox RPCs.

The service-role credential is accepted only at runtime from the private worker
environment. Never place it in frontend code or commit it to the repository.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlparse
from urllib.request import Request, urlopen
from uuid import UUID

from pipeline import ClaimedEvent, JobRecord


class SupabaseDatabaseError(RuntimeError):
    pass


class SupabaseJobRepository:
    def __init__(self, project_url: str, service_role_key: str, timeout: int = 20):
        parsed = urlparse(project_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("A URL do Supabase deve usar HTTPS.")
        if not service_role_key or not service_role_key.strip():
            raise ValueError("A credencial privada do Supabase não foi configurada.")
        if not 1 <= timeout <= 120:
            raise ValueError("Timeout do banco inválido.")
        self.origin = f"{parsed.scheme}://{parsed.netloc}"
        self.base_url = self.origin + "/rest/v1"
        self._key = service_role_key
        self.timeout = timeout

    def _request(self, method: str, path: str, *, payload=None, prefer=None):
        headers = {
            "apikey": self._key,
            "Authorization": f"Bearer {self._key}",
            "Accept": "application/json",
        }
        body = None
        if payload is not None:
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if prefer:
            headers["Prefer"] = prefer
        request = Request(self.base_url + path, data=body, headers=headers, method=method)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
                return json.loads(raw.decode("utf-8")) if raw else None
        except HTTPError as exc:
            detail = exc.read(1024).decode("utf-8", errors="replace")
            raise SupabaseDatabaseError(
                f"Supabase Database retornou HTTP {exc.code}: {detail[:300]}"
            ) from None
        except (URLError, TimeoutError, OSError) as exc:
            raise SupabaseDatabaseError(
                f"Falha de comunicação com Supabase Database ({type(exc).__name__})."
            ) from None
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise SupabaseDatabaseError("Resposta inválida do Supabase Database.") from None

    @staticmethod
    def _uuid(value: str) -> str:
        try:
            return str(UUID(value))
        except (TypeError, ValueError, AttributeError) as exc:
            raise ValueError("Identificador de trabalho inválido.") from exc

    def get_job(self, job_id: str) -> JobRecord | None:
        normalized = self._uuid(job_id)
        query = urlencode({
            "id": f"eq.{normalized}",
            "select": "id,user_id,status,input_payload",
            "limit": "1",
        })
        rows = self._request("GET", "/ai_video_jobs?" + query)
        if not rows:
            return None
        row = rows[0]
        payload = row.get("input_payload")
        if not isinstance(payload, dict):
            raise SupabaseDatabaseError("Entrada JSON do trabalho está inválida.")
        return JobRecord(
            job_id=self._uuid(row["id"]),
            owner_id=self._uuid(row["user_id"]),
            status=row["status"],
            payload=payload,
        )

    def _patch_job(self, job_id: str, filters: str, values: dict) -> None:
        normalized = self._uuid(job_id)
        query = f"?id=eq.{quote(normalized, safe='')}&status=in.{quote(filters, safe='')}"
        rows = self._request(
            "PATCH",
            "/ai_video_jobs" + query,
            payload=values,
            prefer="return=representation",
        )
        if not rows or len(rows) != 1:
            raise SupabaseDatabaseError("O estado do trabalho mudou ou o pedido não foi encontrado.")

    def mark_generating(self, job_id: str) -> None:
        self._patch_job(
            job_id,
            "(queued,preparing,generating,compositing)",
            {
                "status": "generating",
                "progress": 20,
                "message": "Gerando as cenas do vídeo.",
            },
        )

    def mark_completed(self, job_id: str, storage_key: str) -> None:
        normalized = self._uuid(job_id)
        if not storage_key.endswith(f"/{normalized}/final.mp4"):
            raise ValueError("O caminho do resultado não corresponde ao trabalho.")
        self._patch_job(
            job_id,
            "(queued,preparing,generating,compositing)",
            {
                "status": "completed",
                "progress": 100,
                "message": "Vídeo pronto para baixar.",
                "result_storage_path": storage_key,
                "error_code": None,
                "finished_at": datetime.now(timezone.utc).isoformat(),
            },
        )

    def mark_cancelled(self, job_id: str) -> None:
        self._patch_job(
            job_id,
            "(queued,preparing,generating,compositing)",
            {
                "status": "cancelled",
                "message": "Geração cancelada.",
                "finished_at": datetime.now(timezone.utc).isoformat(),
            },
        )


class SupabaseOutboxController:
    def __init__(self, project_url: str, service_role_key: str, timeout: int = 20):
        self.db = SupabaseJobRepository(project_url, service_role_key, timeout)

    def _rpc(self, name: str, payload: dict):
        safe_name = quote(name, safe="")
        return self.db._request("POST", f"/rpc/{safe_name}", payload=payload)

    def claim(self, worker_id: str, batch_size: int = 1, lease_seconds: int = 300):
        rows = self._rpc("claim_ai_video_outbox", {
            "p_worker_id": worker_id,
            "p_batch_size": batch_size,
            "p_lease_seconds": lease_seconds,
        }) or []
        return [
            ClaimedEvent(
                event_id=self.db._uuid(row["id"]),
                job_id=self.db._uuid(row["job_id"]),
                worker_id=worker_id,
            )
            for row in rows
        ]

    def acknowledge(self, event_id: str, worker_id: str) -> bool:
        result = self._rpc("ack_ai_video_outbox", {
            "p_event_id": self.db._uuid(event_id),
            "p_worker_id": worker_id,
        })
        return result is True

    def retry(self, event_id: str, worker_id: str, error: str) -> str:
        result = self._rpc("retry_ai_video_outbox", {
            "p_event_id": self.db._uuid(event_id),
            "p_worker_id": worker_id,
            "p_error": error[:1000],
            "p_max_attempts": 5,
            "p_backoff_seconds": 60,
        })
        if result not in {"scheduled_retry", "dead_lettered", "lease_not_owned"}:
            raise SupabaseDatabaseError("Resposta desconhecida ao reagendar o evento.")
        return result

    def renew(self, event_id: str, worker_id: str) -> bool:
        """Extend an active lease during long-running model inference."""
        result = self._rpc("renew_ai_video_outbox_lease", {
            "p_event_id": self.db._uuid(event_id),
            "p_worker_id": worker_id,
        })
        return result is True
