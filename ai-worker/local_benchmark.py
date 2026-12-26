"""Benchmark harness for a locally installed image-to-video backend.

The harness never downloads models or contacts hosted inference APIs. It only
runs against an explicitly injected backend on the project's own machine.
"""
from __future__ import annotations

import hashlib
import statistics
import time
from dataclasses import dataclass
from typing import Protocol, Sequence


@dataclass(frozen=True)
class BenchmarkCase:
    name: str
    prompt: str
    reference_image: bytes
    duration_seconds: int
    width: int = 576
    height: int = 1024


@dataclass(frozen=True)
class BenchmarkSample:
    case_name: str
    elapsed_seconds: float
    output_bytes: int
    output_sha256: str


@dataclass(frozen=True)
class BenchmarkReport:
    backend_name: str
    device: str
    samples: tuple[BenchmarkSample, ...]
    average_seconds: float
    median_seconds: float
    total_output_bytes: int


class BenchmarkBackend(Protocol):
    @property
    def device(self) -> str: ...

    @property
    def name(self) -> str: ...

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


class BenchmarkError(RuntimeError):
    pass


def run_local_benchmark(
    backend: BenchmarkBackend,
    cases: Sequence[BenchmarkCase],
    *,
    seed: int = 12345,
) -> BenchmarkReport:
    if not cases:
        raise ValueError("Informe ao menos um cenário de benchmark.")
    if not backend.name.strip() or not backend.device.strip():
        raise ValueError("Backend e dispositivo precisam ser identificados.")
    samples: list[BenchmarkSample] = []
    for case in cases:
        if not case.prompt.strip() or not case.reference_image:
            raise ValueError("Cada cenário precisa de prompt e imagem de referência.")
        if not 2 <= case.duration_seconds <= 10:
            raise ValueError("Duração do benchmark deve ficar entre 2 e 10 segundos.")
        if case.width <= 0 or case.height <= 0 or case.height < case.width:
            raise ValueError("Resolução precisa ser vertical e positiva.")
        started = time.perf_counter()
        try:
            output = backend.generate_video(
                prompt=case.prompt,
                reference_image=case.reference_image,
                duration_seconds=case.duration_seconds,
                width=case.width,
                height=case.height,
                seed=seed,
            )
        except Exception as exc:
            raise BenchmarkError(
                f"Falha no cenário {case.name!r} ({type(exc).__name__})."
            ) from None
        elapsed = time.perf_counter() - started
        if (
            not isinstance(output, bytes)
            or len(output) < 12
            or output[4:8] != b"ftyp"
        ):
            raise BenchmarkError(
                f"O cenário {case.name!r} não retornou um MP4 reconhecível."
            )
        samples.append(
            BenchmarkSample(
                case_name=case.name,
                elapsed_seconds=round(elapsed, 4),
                output_bytes=len(output),
                output_sha256=hashlib.sha256(output).hexdigest(),
            )
        )
    times = [sample.elapsed_seconds for sample in samples]
    return BenchmarkReport(
        backend_name=backend.name,
        device=backend.device,
        samples=tuple(samples),
        average_seconds=round(statistics.mean(times), 4),
        median_seconds=round(statistics.median(times), 4),
        total_output_bytes=sum(sample.output_bytes for sample in samples),
    )
