"""Composition root for the project-controlled local AI-video worker.

All infrastructure clients and the concrete model backend are injected by the
private deployment environment. This module never loads weights, reads secrets,
or calls a hosted video-generation service by itself.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ffmpeg_composer import FFmpegSceneComposer
from ffprobe_validator import FFprobeValidator
from local_model_adapter import LocalVideoModelAdapter
from model_runtime import LocalVideoBackend, LocalVideoRuntime
from pipeline import VideoJobPipeline
from safe_download import SafeImageDownloader
from scene_generator import WorkerSceneGenerator
from supabase_repository import SupabaseJobRepository, SupabaseOutboxController
from supabase_storage import SupabasePrivateVideoStorage
from worker import GenerationWorker


@dataclass(frozen=True)
class LocalPipelineComponents:
    """Inspectable handles for health checks and controlled worker startup."""

    pipeline: VideoJobPipeline
    runtime: LocalVideoRuntime
    model_adapter: LocalVideoModelAdapter
    generation_worker: GenerationWorker
    outbox: Any


def build_local_pipeline(
    *,
    backend: LocalVideoBackend | None,
    model_path: str,
    backend_name: str,
    downloader: SafeImageDownloader,
    jobs: Any,
    storage: Any,
    outbox: Any,
    base_seed: int = 1000,
    ffmpeg_path: str = "ffmpeg",
    ffprobe_path: str = "ffprobe",
) -> LocalPipelineComponents:
    """Wire the real local inference path to composition, validation and storage.

    jobs, storage and outbox are injected adapters so tests and private
    deployments can provide their own implementations. No service credential
    is accepted here or stored in this factory.
    """
    runtime = LocalVideoRuntime(
        backend=backend,
        model_path=model_path,
        backend_name=backend_name,
    )
    model_adapter = LocalVideoModelAdapter(
        runtime,
        downloader,
        base_seed=base_seed,
    )
    generation_worker = GenerationWorker(model_adapter)
    pipeline = VideoJobPipeline(
        jobs=jobs,
        generator=WorkerSceneGenerator(generation_worker),
        composer=FFmpegSceneComposer(ffmpeg_path=ffmpeg_path),
        media_validator=FFprobeValidator(ffprobe_path=ffprobe_path),
        storage=storage,
        outbox=outbox,
    )
    return LocalPipelineComponents(
        pipeline=pipeline,
        runtime=runtime,
        model_adapter=model_adapter,
        generation_worker=generation_worker,
        outbox=outbox,
    )


def build_supabase_local_pipeline(
    *,
    project_url: str,
    service_role_key: str,
    backend: LocalVideoBackend | None,
    model_path: str,
    backend_name: str,
    downloader: SafeImageDownloader,
    base_seed: int = 1000,
    ffmpeg_path: str = "ffmpeg",
    ffprobe_path: str = "ffprobe",
) -> LocalPipelineComponents:
    """Create private Supabase adapters and wire them to local model inference.

    Call only from the trusted worker process with credentials supplied by its
    secret environment. Applying database migrations and provisioning a GPU
    model remain separate deployment steps.
    """
    jobs = SupabaseJobRepository(project_url, service_role_key)
    storage = SupabasePrivateVideoStorage(project_url, service_role_key)
    outbox = SupabaseOutboxController(project_url, service_role_key)
    return build_local_pipeline(
        backend=backend,
        model_path=model_path,
        backend_name=backend_name,
        downloader=downloader,
        jobs=jobs,
        storage=storage,
        outbox=outbox,
        base_seed=base_seed,
        ffmpeg_path=ffmpeg_path,
        ffprobe_path=ffprobe_path,
    )


def build_wan22_backend(
    *,
    repo_directory: str,
    model_path: str,
    device: str,
    python_executable: str = "python",
    timeout_seconds: int = 1800,
    frame_rate: int = 24,
    offload_model: bool = True,
):
    """Compose the official Wan2.2 CLI with the strict local backend boundary.

    This only creates adapters. It does not install the Wan2.2 checkout,
    download weights, allocate a GPU, or prove that inference will succeed.
    """
    from wan22_backend import Wan22TI2V5BBackend
    from wan22_cli import Wan22CliPipeline

    cli = Wan22CliPipeline(
        repo_directory=repo_directory,
        python_executable=python_executable,
        timeout_seconds=timeout_seconds,
        frame_rate=frame_rate,
        offload_model=offload_model,
    )
    return Wan22TI2V5BBackend(
        pipeline=cli,
        model_directory=model_path,
        device=device,
    )


def build_wan22_local_pipeline(
    *,
    repo_directory: str,
    model_path: str,
    device: str,
    downloader: SafeImageDownloader,
    jobs: Any,
    storage: Any,
    outbox: Any,
    python_executable: str = "python",
    timeout_seconds: int = 1800,
    frame_rate: int = 24,
    offload_model: bool = True,
    base_seed: int = 1000,
    ffmpeg_path: str = "ffmpeg",
    ffprobe_path: str = "ffprobe",
) -> LocalPipelineComponents:
    """Build the complete local Wan2.2 -> worker -> MP4 pipeline.

    Infrastructure adapters are injected by the trusted deployment. This
    factory is the single composition entrypoint for a GPU worker; it does not
    provision the GPU, install model code/weights, or apply Supabase migrations.
    """
    backend = build_wan22_backend(
        repo_directory=repo_directory,
        model_path=model_path,
        device=device,
        python_executable=python_executable,
        timeout_seconds=timeout_seconds,
        frame_rate=frame_rate,
        offload_model=offload_model,
    )
    return build_local_pipeline(
        backend=backend,
        model_path=model_path,
        backend_name="Wan2.2-TI2V-5B",
        downloader=downloader,
        jobs=jobs,
        storage=storage,
        outbox=outbox,
        base_seed=base_seed,
        ffmpeg_path=ffmpeg_path,
        ffprobe_path=ffprobe_path,
    )


def build_wan22_supabase_local_pipeline(
    *,
    project_url: str,
    service_role_key: str,
    repo_directory: str,
    model_path: str,
    device: str,
    downloader: SafeImageDownloader,
    python_executable: str = "python",
    timeout_seconds: int = 1800,
    frame_rate: int = 24,
    offload_model: bool = True,
    base_seed: int = 1000,
    ffmpeg_path: str = "ffmpeg",
    ffprobe_path: str = "ffprobe",
) -> LocalPipelineComponents:
    """Build the full Wan2.2 worker with private Supabase adapters."""
    backend = build_wan22_backend(
        repo_directory=repo_directory,
        model_path=model_path,
        device=device,
        python_executable=python_executable,
        timeout_seconds=timeout_seconds,
        frame_rate=frame_rate,
        offload_model=offload_model,
    )
    return build_supabase_local_pipeline(
        project_url=project_url,
        service_role_key=service_role_key,
        backend=backend,
        model_path=model_path,
        backend_name="Wan2.2-TI2V-5B",
        downloader=downloader,
        base_seed=base_seed,
        ffmpeg_path=ffmpeg_path,
        ffprobe_path=ffprobe_path,
    )
