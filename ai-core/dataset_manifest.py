"""Project-owned dataset manifest validation for the first-party AI core.

Standard-library only. This module validates metadata and file integrity; it
does not claim that data is licensed, consented, representative, or suitable
for training merely because a manifest passes validation.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1
SPLITS = {"train", "validation", "test"}
MEDIA_TYPES = {"image", "video"}
REQUIRED_SAMPLE_FIELDS = {
    "id", "split", "media_path", "sha256", "media_type",
    "source", "license", "consent", "tags",
}


@dataclass(frozen=True)
class ValidationIssue:
    sample_id: str
    message: str


@dataclass(frozen=True)
class ManifestReport:
    dataset_id: str
    sample_count: int
    split_counts: dict[str, int]
    issues: tuple[ValidationIssue, ...]

    @property
    def valid(self) -> bool:
        return not self.issues


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_manifest(manifest_path: str | Path) -> ManifestReport:
    path = Path(manifest_path).resolve()
    root = path.parent
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Versão ou estrutura do manifesto não suportada.")
    dataset_id = raw.get("dataset_id")
    samples = raw.get("samples")
    if not isinstance(dataset_id, str) or not dataset_id.strip():
        raise ValueError("dataset_id obrigatório.")
    if not isinstance(samples, list):
        raise ValueError("samples precisa ser uma lista.")

    issues: list[ValidationIssue] = []
    counts = {split: 0 for split in sorted(SPLITS)}
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()

    for item in samples:
        sample_id = item.get("id", "") if isinstance(item, dict) else ""
        sample_id = sample_id if isinstance(sample_id, str) else ""
        if not isinstance(item, dict) or not REQUIRED_SAMPLE_FIELDS.issubset(item):
            issues.append(ValidationIssue(sample_id, "Campos obrigatórios ausentes."))
            continue
        if not sample_id.strip() or sample_id in seen_ids:
            issues.append(ValidationIssue(sample_id, "ID vazio ou duplicado."))
        seen_ids.add(sample_id)

        split = item["split"]
        if split not in SPLITS:
            issues.append(ValidationIssue(sample_id, "Divisão inválida."))
        else:
            counts[split] += 1

        media_type = item["media_type"]
        if media_type not in MEDIA_TYPES:
            issues.append(ValidationIssue(sample_id, "Tipo de mídia inválido."))

        relative = item["media_path"]
        if not isinstance(relative, str) or not relative.strip():
            issues.append(ValidationIssue(sample_id, "Caminho de mídia inválido."))
            continue
        media = (root / relative).resolve()
        try:
            media.relative_to(root)
        except ValueError:
            issues.append(ValidationIssue(sample_id, "Caminho fora da pasta do dataset."))
            continue
        if relative in seen_paths:
            issues.append(ValidationIssue(sample_id, "Arquivo repetido no manifesto."))
        seen_paths.add(relative)
        if not media.is_file():
            issues.append(ValidationIssue(sample_id, "Arquivo não encontrado."))
        else:
            expected = item["sha256"]
            if not isinstance(expected, str) or len(expected) != 64:
                issues.append(ValidationIssue(sample_id, "SHA-256 inválido."))
            elif _sha256(media) != expected.lower():
                issues.append(ValidationIssue(sample_id, "SHA-256 não confere."))

        for field in ("source", "license"):
            if not isinstance(item[field], str) or not item[field].strip():
                issues.append(ValidationIssue(sample_id, f"{field} precisa ser informado."))
        if not isinstance(item["consent"], bool):
            issues.append(ValidationIssue(sample_id, "consent precisa ser booleano."))
        if not isinstance(item["tags"], list) or not all(
            isinstance(tag, str) for tag in item["tags"]
        ):
            issues.append(ValidationIssue(sample_id, "tags precisa ser uma lista de textos."))

    return ManifestReport(dataset_id, len(samples), counts, tuple(issues))
