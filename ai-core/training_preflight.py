"""Strict preflight checks for authorized local frame-autoencoder datasets."""
from __future__ import annotations

from typing import Iterable


class TrainingPreflightError(ValueError):
    """Raised when a dataset is not ready for a reproducible training run."""


def validate_frame_autoencoder_dataset(
    train_batches: Iterable,
    validation_batches: Iterable,
    *,
    train_source_ids,
    validation_source_ids,
    min_height: int = 16,
    min_width: int = 16,
) -> dict:
    """Validate normalized RGB NCHW batches and disjoint source/session IDs.

    Batches are materialized so generators are safe to pass to the subsequent
    training loop. The returned lists should be used as that loop's inputs.
    """
    try:
        import torch
    except ImportError as exc:
        raise TrainingPreflightError(
            "PyTorch é necessário para validar os lotes locais."
        ) from exc

    train_ids = {str(value).strip() for value in train_source_ids if str(value).strip()}
    validation_ids = {
        str(value).strip() for value in validation_source_ids if str(value).strip()
    }
    if not train_ids or not validation_ids:
        raise TrainingPreflightError("Informe IDs de origem/sessão para treino e validação.")
    overlap = train_ids & validation_ids
    if overlap:
        raise TrainingPreflightError(
            "Há origem/sessão repetida entre treino e validação: "
            + ", ".join(sorted(overlap))
        )

    def materialize_and_check(source, label):
        batches = list(source)
        if not batches:
            raise TrainingPreflightError(f"O conjunto {label} está vazio.")
        checked = []
        for index, item in enumerate(batches):
            batch = item[0] if isinstance(item, (tuple, list)) else item
            if not isinstance(batch, torch.Tensor):
                raise TrainingPreflightError(f"Lote {index} de {label}: esperado tensor PyTorch.")
            if batch.ndim != 4 or batch.shape[1] != 3:
                raise TrainingPreflightError(f"Lote {index} de {label}: esperado formato [B,3,H,W].")
            if batch.shape[0] < 1 or batch.shape[2] < min_height or batch.shape[3] < min_width:
                raise TrainingPreflightError(f"Lote {index} de {label}: dimensões insuficientes.")
            if not bool(torch.isfinite(batch).all()):
                raise TrainingPreflightError(f"Lote {index} de {label}: contém NaN ou infinito.")
            if bool((batch < 0).any()) or bool((batch > 1).any()):
                raise TrainingPreflightError(f"Lote {index} de {label}: pixels devem estar normalizados em [0,1].")
            checked.append(batch)
        return checked

    train = materialize_and_check(train_batches, "treino")
    validation = materialize_and_check(validation_batches, "validação")
    return {
        "train_batches": train,
        "validation_batches": validation,
        "train_batch_count": len(train),
        "validation_batch_count": len(validation),
        "train_source_count": len(train_ids),
        "validation_source_count": len(validation_ids),
        "source_overlap_count": 0,
        "status": "preflight-passed",
        "training_performed": False,
    }
