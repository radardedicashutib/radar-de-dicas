"""Polling loop for the durable AI-video outbox.

This runner only coordinates claimed events. A real SceneGenerator and
Mp4Composer must be injected; no model or rendering implementation is bundled.
"""
from __future__ import annotations

import logging
from threading import Event
from typing import Protocol

from pipeline import ClaimedEvent, VideoJobPipeline

logger = logging.getLogger(__name__)


class ClaimingOutbox(Protocol):
    def claim(
        self, worker_id: str, batch_size: int = 1, lease_seconds: int = 300
    ) -> list[ClaimedEvent]: ...


class WorkerRunner:
    def __init__(
        self,
        outbox: ClaimingOutbox,
        pipeline: VideoJobPipeline,
        worker_id: str,
        *,
        batch_size: int = 1,
        lease_seconds: int = 300,
        poll_interval: float = 2.0,
        error_interval: float = 5.0,
    ):
        if not worker_id or not worker_id.strip() or len(worker_id) > 128:
            raise ValueError("Identificador do worker inválido.")
        if not 1 <= batch_size <= 100:
            raise ValueError("Tamanho do lote deve ficar entre 1 e 100.")
        if not 30 <= lease_seconds <= 86400:
            raise ValueError("Lease deve ficar entre 30 e 86400 segundos.")
        if not 0.1 <= poll_interval <= 300:
            raise ValueError("Intervalo de consulta inválido.")
        if not 0.1 <= error_interval <= 300:
            raise ValueError("Intervalo após erro inválido.")
        self.outbox = outbox
        self.pipeline = pipeline
        self.worker_id = worker_id.strip()
        self.batch_size = batch_size
        self.lease_seconds = lease_seconds
        self.poll_interval = poll_interval
        self.error_interval = error_interval

    def run_once(self) -> dict[str, int]:
        """Claim one batch, process it, and return outcome counters."""
        events = self.outbox.claim(
            self.worker_id,
            batch_size=self.batch_size,
            lease_seconds=self.lease_seconds,
        )
        counts = {"claimed": len(events), "acknowledged": 0, "retried": 0, "other": 0}
        for event in events:
            try:
                outcome = self.pipeline.process(event)
            except Exception as exc:
                # Do not log job payloads, credentials, or arbitrary exception text.
                logger.error("Falha ao processar evento (%s).", type(exc).__name__)
                counts["other"] += 1
                continue
            if outcome == "acknowledged":
                counts["acknowledged"] += 1
            elif outcome in {"scheduled_retry", "dead_lettered", "lease_not_owned"}:
                counts["retried"] += 1
            else:
                counts["other"] += 1
        return counts

    def run_forever(self, stop_event: Event) -> None:
        """Poll until stop_event is set; wait rather than spin on an empty queue."""
        while not stop_event.is_set():
            try:
                result = self.run_once()
                delay = self.poll_interval if result["claimed"] == 0 else 0
            except Exception as exc:
                logger.error("Consulta da fila falhou (%s).", type(exc).__name__)
                delay = self.error_interval
            if delay:
                stop_event.wait(delay)
