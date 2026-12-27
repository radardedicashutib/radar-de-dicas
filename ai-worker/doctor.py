"""Read-only diagnostic for the private AI-video worker host.

Run with: python ai-worker/doctor.py
This script does not install software, download weights, contact Supabase,
or change the machine. It only reports local Python, FFmpeg and NVIDIA status.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
from typing import Any


def _version(executable: str | None) -> str | None:
    if not executable:
        return None
    try:
        result = subprocess.run(
            [executable, "-version"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    first_line = (result.stdout or result.stderr).splitlines()
    return first_line[0].strip() if result.returncode == 0 and first_line else None


def _nvidia_status() -> dict[str, Any]:
    executable = shutil.which("nvidia-smi")
    if not executable:
        return {"available": False, "reason": "nvidia-smi não encontrado"}
    try:
        result = subprocess.run(
            [
                executable,
                "--query-gpu=name,memory.total,memory.free",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {"available": False, "reason": type(exc).__name__}
    if result.returncode != 0 or not result.stdout.strip():
        return {"available": False, "reason": "GPU NVIDIA não foi listada"}
    devices = []
    for line in result.stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) == 3:
            devices.append(
                {
                    "name": parts[0],
                    "memory_total_mb": _integer(parts[1]),
                    "memory_free_mb": _integer(parts[2]),
                }
            )
    return {
        "available": bool(devices),
        "devices": devices,
        "reason": None if devices else "Resposta do nvidia-smi inválida",
    }


def _integer(value: str) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None



def _memory_status() -> dict[str, int | None]:
    """Return host RAM in MiB when the OS exposes it without extra packages."""
    total = available = None
    try:
        if hasattr(os, "sysconf"):
            page_size = int(os.sysconf("SC_PAGE_SIZE"))
            total_pages = int(os.sysconf("SC_PHYS_PAGES"))
            total = page_size * total_pages // (1024 * 1024)
    except (OSError, ValueError, TypeError):
        pass
    try:
        with open("/proc/meminfo", "r", encoding="ascii") as handle:
            values = {}
            for line in handle:
                key, _, raw = line.partition(":")
                if key in ("MemAvailable", "MemTotal"):
                    values[key] = int(raw.strip().split()[0]) // 1024
            total = values.get("MemTotal", total)
            available = values.get("MemAvailable")
    except (OSError, ValueError, IndexError):
        pass
    return {"total_mb": total, "available_mb": available}


def _disk_status() -> dict[str, int | None]:
    try:
        usage = shutil.disk_usage(os.getcwd())
        return {
            "total_gb": round(usage.total / (1024 ** 3), 2),
            "free_gb": round(usage.free / (1024 ** 3), 2),
        }
    except OSError:
        return {"total_gb": None, "free_gb": None}


def collect_diagnostics() -> dict[str, Any]:
    ffmpeg = _version(shutil.which("ffmpeg"))
    ffprobe = _version(shutil.which("ffprobe"))
    nvidia = _nvidia_status()

    torch_info: dict[str, Any] = {
        "installed": False,
        "cuda_available": False,
        "cuda_version": None,
        "devices": [],
        "reason": "PyTorch não instalado",
    }
    try:
        import torch  # type: ignore
        torch_info["installed"] = True
        torch_info["cuda_available"] = bool(torch.cuda.is_available())
        torch_info["cuda_version"] = getattr(torch.version, "cuda", None)
        if torch_info["cuda_available"]:
            torch_info["devices"] = [
                {
                    "name": torch.cuda.get_device_name(index),
                    "memory_total_mb": int(
                        torch.cuda.get_device_properties(index).total_memory
                        / (1024 * 1024)
                    ),
                }
                for index in range(torch.cuda.device_count())
            ]
            torch_info["reason"] = None
        else:
            torch_info["reason"] = "PyTorch não detectou CUDA"
    except Exception as exc:
        torch_info["reason"] = f"Falha ao consultar PyTorch ({type(exc).__name__})"

    return {
        "diagnostic": "robo-video-worker-doctor",
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "memory": _memory_status(),
        "disk_at_working_directory": _disk_status(),
        "ffmpeg": {"available": ffmpeg is not None, "version": ffmpeg},
        "ffprobe": {"available": ffprobe is not None, "version": ffprobe},
        "nvidia": nvidia,
        "pytorch": torch_info,
        "model_installed": False,
        "generative_video_ready": False,
        "notes": [
            "Diagnóstico somente de leitura; nenhum pacote ou modelo foi instalado.",
            "RAM e disco são leituras do host local; espaço livre não garante que caibam os dados/modelos.",
            "GPU detectada não comprova compatibilidade nem qualidade de inferência.",
            "Não habilite a geração até instalar o modelo licenciado e passar no benchmark real.",
        ],
    }


def main() -> int:
    report = collect_diagnostics()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
