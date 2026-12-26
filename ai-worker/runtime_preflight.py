"""Preflight checks before enabling local photorealistic video inference.

This module does not install packages, download weights, or select a model.
It checks an operator-provided model directory and reports what remains to be
verified before the GPU backend may be enabled.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


MANIFEST_NAME = "model-manifest.json"
REQUIRED_FIELDS = (
    "model_id",
    "model_version",
    "weights_files",
    "license",
    "license_reviewed",
    "supports_image_to_video",
    "supports_portrait",
)


@dataclass(frozen=True)
class PreflightReport:
    ready_for_backend_validation: bool
    model_directory: str
    model_id: str | None
    checks: dict[str, bool]
    warnings: tuple[str, ...]
    errors: tuple[str, ...]


def _load_manifest(model_dir: Path) -> dict:
    path = model_dir / MANIFEST_NAME
    if not path.is_file():
        raise ValueError(f"Manifesto obrigatório ausente: {MANIFEST_NAME}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Manifesto do modelo inválido ou ilegível.") from exc
    if not isinstance(value, dict):
        raise ValueError("O manifesto precisa ser um objeto JSON.")
    missing = [field for field in REQUIRED_FIELDS if field not in value]
    if missing:
        raise ValueError("Campos ausentes no manifesto: " + ", ".join(missing))
    return value


def run_preflight(
    model_directory: str,
    *,
    cuda_probe: Callable[[], tuple[bool, str]] | None = None,
) -> PreflightReport:
    """Inspect local model metadata and GPU visibility without loading weights."""
    root = Path(model_directory).expanduser()
    checks = {
        "directory_exists": root.is_absolute() and root.is_dir(),
        "manifest_valid": False,
        "weights_present": False,
        "weights_checksum_valid": False,
        "weights_file_count": 0,
        "license_reviewed": False,
        "image_to_video_declared": False,
        "portrait_declared": False,
        "cuda_visible": False,
    }
    errors: list[str] = []
    warnings: list[str] = [
        "A pré-verificação não prova compatibilidade, qualidade ou velocidade do modelo.",
        "É obrigatório executar benchmark real e validar a licença antes de produção.",
    ]
    manifest = None
    if not checks["directory_exists"]:
        errors.append("O diretório absoluto do modelo não foi encontrado.")
    else:
        try:
            manifest = _load_manifest(root)
            checks["manifest_valid"] = True
        except ValueError as exc:
            errors.append(str(exc))

    model_id = None
    if manifest is not None:
        model_id = str(manifest.get("model_id") or "").strip() or None
        model_version = str(manifest.get("model_version") or "").strip()
        if model_id is None:
            errors.append("O manifesto precisa informar um model_id não vazio.")
        if not model_version:
            errors.append("O manifesto precisa informar um model_version não vazio.")
        weights_entries = manifest.get("weights_files")
        valid_entries = isinstance(weights_entries, list) and bool(weights_entries)
        if not valid_entries:
            errors.append("O manifesto precisa listar weights_files com caminho e SHA-256.")
        else:
            checks["weights_file_count"] = len(weights_entries)
            checks["weights_present"] = True
            checks["weights_checksum_valid"] = True
            seen_paths: set[str] = set()
            for entry in weights_entries:
                if not isinstance(entry, dict):
                    checks["weights_present"] = False
                    checks["weights_checksum_valid"] = False
                    continue
                relative_name = entry.get("path")
                expected_hash = entry.get("sha256")
                if not isinstance(relative_name, str) or not relative_name.strip():
                    checks["weights_present"] = False
                    checks["weights_checksum_valid"] = False
                    continue
                weights_path = (root / relative_name).resolve()
                try:
                    weights_path.relative_to(root.resolve())
                except ValueError:
                    checks["weights_present"] = False
                    checks["weights_checksum_valid"] = False
                    continue
                if relative_name in seen_paths:
                    checks["weights_present"] = False
                    checks["weights_checksum_valid"] = False
                    continue
                seen_paths.add(relative_name)
                if not weights_path.is_file():
                    checks["weights_present"] = False
                    checks["weights_checksum_valid"] = False
                    continue
                if (
                    not isinstance(expected_hash, str)
                    or len(expected_hash) != 64
                    or any(char not in "0123456789abcdefABCDEF" for char in expected_hash)
                ):
                    checks["weights_checksum_valid"] = False
                    continue
                digest = hashlib.sha256()
                try:
                    with weights_path.open("rb") as model_file:
                        for chunk in iter(lambda: model_file.read(8 * 1024 * 1024), b""):
                            digest.update(chunk)
                    if digest.hexdigest().lower() != expected_hash.lower():
                        checks["weights_checksum_valid"] = False
                except OSError:
                    checks["weights_checksum_valid"] = False

        if not checks["weights_present"]:
            errors.append("Um ou mais arquivos de pesos estão ausentes, duplicados ou fora do diretório do modelo.")
        if not checks["weights_checksum_valid"]:
            errors.append("O SHA-256 de um ou mais arquivos de pesos está ausente ou não confere.")

        checks["license_reviewed"] = (
            manifest.get("license_reviewed") is True
            and isinstance(manifest.get("license"), str)
            and bool(manifest["license"].strip())
        )
        if not checks["license_reviewed"]:
            errors.append("A licença do checkpoint precisa ser identificada e revisada.")
        checks["image_to_video_declared"] = manifest.get("supports_image_to_video") is True
        if not checks["image_to_video_declared"]:
            errors.append("O manifesto não confirma suporte a imagem-para-vídeo.")
        checks["portrait_declared"] = manifest.get("supports_portrait") is True
        if not checks["portrait_declared"]:
            errors.append("O manifesto não confirma suporte ao formato vertical.")

    if cuda_probe is None:
        try:
            import torch  # type: ignore
            cuda_ok = bool(torch.cuda.is_available())
            device = torch.cuda.get_device_name(0) if cuda_ok else "CUDA indisponível"
        except Exception as exc:
            cuda_ok, device = False, f"PyTorch/CUDA não disponível ({type(exc).__name__})"
    else:
        try:
            cuda_ok, device = cuda_probe()
        except Exception as exc:
            cuda_ok, device = False, f"Falha na verificação CUDA ({type(exc).__name__})"
    checks["cuda_visible"] = bool(cuda_ok)
    if not cuda_ok:
        errors.append("GPU CUDA não detectada pelo ambiente Python.")
    else:
        warnings.append(f"GPU detectada: {device}. A VRAM livre ainda precisa ser medida.")

    return PreflightReport(
        ready_for_backend_validation=not errors,
        model_directory=str(root),
        model_id=model_id,
        checks=checks,
        warnings=tuple(warnings),
        errors=tuple(errors),
    )
