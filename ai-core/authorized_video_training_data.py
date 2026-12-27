"""Preflight for legally documented, group-isolated video training manifests."""
from __future__ import annotations
import json
from pathlib import Path
from dataset_manifest import validate_manifest


def validate_authorized_video_training_manifest(manifest_path):
    path = Path(manifest_path).expanduser().resolve()
    report = validate_manifest(path)
    if not report.valid:
        raise ValueError("manifesto de dataset inválido: " + "; ".join(issue.message for issue in report.issues[:8]))
    raw = json.loads(path.read_text(encoding="utf-8"))
    groups_by_split = {"train": set(), "validation": set(), "test": set()}
    video_counts = {"train": 0, "validation": 0, "test": 0}
    for sample in raw["samples"]:
        if sample.get("media_type") not in ("video", "image"):
            raise ValueError("tipo de mídia de treinamento inválido.")
        if sample.get("media_type") == "video":
            video_counts[sample["split"]] += 1
        if sample.get("consent") is not True:
            raise ValueError("amostra sem consentimento explícito bloqueia treinamento.")
        if not isinstance(sample.get("license"), str) or not sample["license"].strip():
            raise ValueError("licença/origem precisa estar documentada.")
        group = sample.get("group_id")
        if not isinstance(group, str) or not group.strip():
            raise ValueError("group_id obrigatório para isolar sessões/origens.")
        groups_by_split[sample["split"]].add(group)
    if any(not groups_by_split[name] for name in ("train", "validation", "test")):
        raise ValueError("train, validation e test precisam conter grupos separados.")
    if any(video_counts[name] == 0 for name in ("train", "validation", "test")):
        raise ValueError("cada divisão precisa conter ao menos um clipe de vídeo.")
    if groups_by_split["train"] & groups_by_split["validation"] or groups_by_split["train"] & groups_by_split["test"] or groups_by_split["validation"] & groups_by_split["test"]:
        raise ValueError("group_id repetido entre train, validation e test; risco de vazamento.")
    return {"dataset_id": report.dataset_id, "sample_count": report.sample_count,
            "split_counts": report.split_counts, "authorized_metadata": True,
            "group_isolated": True}
