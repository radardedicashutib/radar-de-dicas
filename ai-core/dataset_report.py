"""Human-readable dataset summary built from the first-party curation checks.

Standard-library only. This reports metadata and validation findings; it does
not certify rights, visual quality, or model-training suitability.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from dataset_audit import audit_samples
from dataset_manifest import validate_manifest
from media_probe import detect_media_format
from mp4_metadata import read_mp4_metadata


def build_dataset_report(manifest_path: str | Path) -> dict[str, Any]:
    path = Path(manifest_path)
    raw = json.loads(path.read_text(encoding="utf-8"))
    validation = validate_manifest(path)
    audit = audit_samples(raw["samples"])

    formats: dict[str, int] = {}
    detected_unknown = 0
    video_metadata: list[dict[str, Any]] = []
    for sample in raw["samples"]:
        media_path = path.parent / sample["media_path"]
        detected = detect_media_format(media_path)
        if detected is None:
            detected_unknown += 1
        else:
            formats[detected] = formats.get(detected, 0) + 1
            if detected == "mp4":
                metadata = read_mp4_metadata(media_path)
                if metadata is not None:
                    video_metadata.append({"sample_id": sample["id"], **metadata})

    return {
        "dataset_id": validation.dataset_id,
        "sample_count": validation.sample_count,
        "split_counts": validation.split_counts,
        "detected_formats": dict(sorted(formats.items())),
        "unknown_format_count": detected_unknown,
        "mp4_metadata_count": len(video_metadata),
        "mp4_videos": video_metadata,
        "manifest_valid": validation.valid,
        "manifest_issue_count": len(validation.issues),
        "audit_passed": audit.passed,
        "eligible_metadata_count": audit.eligible_count,
        "audit_issue_counts": {
            severity: sum(1 for issue in audit.issues if issue.severity == severity)
            for severity in ("error", "warning")
        },
        "training_ready": validation.valid and audit.passed and detected_unknown == 0,
        "limitations": [
            "Relatório baseado em metadados e assinaturas de arquivo.",
            "Não comprova direitos autorais, consentimento legal ou qualidade visual.",
            "A leitura de MP4 mede duração e dimensões declaradas no contêiner, mas não decodifica quadros nem avalia movimento ou fidelidade do produto.",
            "Não significa que exista um modelo generativo treinado.",
        ],
    }


def render_report(manifest_path: str | Path) -> str:
    return json.dumps(build_dataset_report(manifest_path), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Resume and audits a dataset manifest.")
    parser.add_argument("manifest", help="Path to dataset manifest JSON")
    args = parser.parse_args()
    print(render_report(args.manifest))
