"""Cross-record dataset audit, complementary to dataset_manifest validation.

This module checks curation risks that require comparing multiple samples:
content-hash duplication across splits and training eligibility metadata.
It does not inspect visual quality, establish legal rights, or infer consent.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class AuditIssue:
    sample_id: str
    code: str
    message: str
    severity: str


@dataclass(frozen=True)
class DatasetAuditReport:
    sample_count: int
    eligible_count: int
    issues: tuple[AuditIssue, ...]

    @property
    def passed(self) -> bool:
        return not any(issue.severity == "error" for issue in self.issues)


def audit_samples(samples: Iterable[Mapping[str, object]]) -> DatasetAuditReport:
    """Audit records without modifying them or reading/downloading media."""
    rows = list(samples)
    issues: list[AuditIssue] = []
    hash_splits: dict[str, set[str]] = defaultdict(set)
    hash_ids: dict[str, list[str]] = defaultdict(list)
    eligible = 0

    for index, row in enumerate(rows):
        if not isinstance(row, Mapping):
            issues.append(AuditIssue(str(index), "invalid_record", "Registro não é um objeto.", "error"))
            continue

        raw_id = row.get("id")
        sample_id = raw_id.strip() if isinstance(raw_id, str) else ""
        if not sample_id:
            sample_id = f"linha-{index + 1}"
            issues.append(AuditIssue(sample_id, "missing_id", "Amostra sem ID válido.", "error"))

        digest = row.get("sha256")
        split = row.get("split")
        if isinstance(digest, str) and digest.strip():
            normalized = digest.strip().lower()
            hash_ids[normalized].append(sample_id)
            if isinstance(split, str) and split in {"train", "validation", "test"}:
                hash_splits[normalized].add(split)

        consent = row.get("consent")
        source = row.get("source")
        license_name = row.get("license")
        if consent is not True:
            issues.append(AuditIssue(
                sample_id, "consent_not_confirmed",
                "Consentimento não está confirmado como verdadeiro; não usar no treinamento.",
                "error",
            ))
        if not isinstance(source, str) or not source.strip():
            issues.append(AuditIssue(sample_id, "missing_source", "Origem da amostra não informada.", "error"))
        if not isinstance(license_name, str) or not license_name.strip():
            issues.append(AuditIssue(sample_id, "missing_license", "Licença da amostra não informada.", "error"))

        if consent is True and isinstance(source, str) and source.strip() and isinstance(license_name, str) and license_name.strip():
            eligible += 1

    for digest, ids in hash_ids.items():
        if len(ids) > 1:
            splits = hash_splits[digest]
            cross_split = len(splits) > 1
            severity = "error" if cross_split else "warning"
            code = "hash_leakage" if cross_split else "duplicate_content"
            message = (
                "Mesmo conteúdo aparece em divisões diferentes; risco de vazamento entre treino/validação/teste."
                if cross_split else
                "Mesmo hash aparece mais de uma vez; revisar duplicidade do dataset."
            )
            for sample_id in ids:
                issues.append(AuditIssue(sample_id, code, message, severity))

    return DatasetAuditReport(len(rows), eligible, tuple(issues))
