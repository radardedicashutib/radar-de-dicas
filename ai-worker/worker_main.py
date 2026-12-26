"""Production entrypoint for the private Wan2.2 GPU worker.

Required environment variables:
  SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, WAN22_REPO_DIR, WAN22_MODEL_DIR,
  IMAGE_HOST_ALLOWLIST (comma-separated exact CDN hostnames).
Optional: WAN22_DEVICE, WORKER_ID, WORKER_POLL_INTERVAL, WORKER_LEASE_SECONDS,
WAN22_TIMEOUT_SECONDS, WAN22_FRAME_RATE, WAN22_OFFLOAD_MODEL.

This process is intended for a trusted private GPU host, never the browser.
"""
from __future__ import annotations

import logging
import os
import signal
import socket
import sys
from threading import Event

from local_pipeline_factory import build_wan22_local_pipeline
from runtime_preflight import run_preflight
from runner import WorkerRunner
from safe_download import SafeImageDownloader


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Variável obrigatória ausente: {name}")
    return value


def _integer(name: str, default: int, minimum: int, maximum: int) -> int:
    raw = os.environ.get(name, str(default)).strip()
    try:
        value = int(raw)
    except ValueError:
        raise RuntimeError(f"Configuração inválida: {name}") from None
    if not minimum <= value <= maximum:
        raise RuntimeError(f"Configuração fora do limite: {name}")
    return value


def _boolean(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "sim"}:
        return True
    if normalized in {"0", "false", "no", "nao", "não"}:
        return False
    raise RuntimeError(f"Configuração inválida: {name}")


def main() -> int:
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    project_url = _required("SUPABASE_URL")
    service_key = _required("SUPABASE_SERVICE_ROLE_KEY")
    wan_repo = _required("WAN22_REPO_DIR")
    model_dir = _required("WAN22_MODEL_DIR")
    allowlist = frozenset(
        item.strip().lower().rstrip(".")
        for item in _required("IMAGE_HOST_ALLOWLIST").split(",")
        if item.strip()
    )
    if not allowlist:
        raise RuntimeError("IMAGE_HOST_ALLOWLIST precisa conter ao menos um domínio.")

    # Fail closed before connecting to the queue: validate weights, hashes,
    # reviewed license declaration, I2V/portrait declarations and CUDA visibility.
    report = run_preflight(model_dir)
    if not report.ready_for_backend_validation:
        for error in report.errors:
            logging.error("Preflight bloqueou o worker: %s", error)
        return 2
    for warning in report.warnings:
        logging.warning("%s", warning)

    device = os.environ.get("WAN22_DEVICE", "cuda:0").strip()
    worker_id = os.environ.get("WORKER_ID", f"{socket.gethostname()}-{os.getpid()}")[:120]
    timeout = _integer("WAN22_TIMEOUT_SECONDS", 1800, 60, 7200)
    frame_rate = _integer("WAN22_FRAME_RATE", 24, 1, 60)
    lease_seconds = _integer("WORKER_LEASE_SECONDS", 3600, 30, 3600)
    poll_interval = float(os.environ.get("WORKER_POLL_INTERVAL", "2"))
    if not 0.1 <= poll_interval <= 300:
        raise RuntimeError("WORKER_POLL_INTERVAL deve ficar entre 0.1 e 300 segundos.")

    components = build_wan22_local_pipeline(
        repo_directory=wan_repo,
        model_path=model_dir,
        device=device,
        downloader=SafeImageDownloader(allowlist),
        jobs=None,  # The factory creates the authenticated Supabase adapters below.
        storage=None,
        outbox=None,
        project_url=project_url,
        service_role_key=service_key,
        timeout_seconds=timeout,
        frame_rate=frame_rate,
        offload_model=_boolean("WAN22_OFFLOAD_MODEL", True),
    )
    if not components.runtime.ready or not components.generation_worker.ready:
        logging.error("O backend local não passou na verificação de prontidão.")
        return 3

    # build_wan22_local_pipeline receives Supabase adapters through the
    # dedicated helper below; no credentials are logged or passed to the model.
    runner = WorkerRunner(
        components.outbox,
        components.pipeline,
        worker_id,
        batch_size=1,
        lease_seconds=lease_seconds,
        poll_interval=poll_interval,
    )
    stop = Event()

    def request_stop(_signum, _frame):
        stop.set()

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    logging.info("Worker Wan2.2 iniciado; geração habilitada somente neste host privado.")
    runner.run_forever(stop)
    logging.info("Worker encerrado com segurança.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        logging.basicConfig(level=logging.ERROR)
        logging.error("Inicialização do worker falhou (%s).", type(exc).__name__)
        raise SystemExit(1)
