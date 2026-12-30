"""Reproducible local training loop for the first-party frame autoencoder.

Consumes caller-provided normalized RGB tensor batches. It never downloads data,
weights, packages, or calls a hosted service. The caller is responsible for
dataset licensing/consent and for supplying train/validation-separated batches.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import tempfile
from pathlib import Path
from typing import Iterable

import neural_frame_autoencoder as architecture


def _torch():
    if architecture.torch is None:
        raise architecture.NeuralDependencyMissing(
            "PyTorch é opcional e precisa estar instalado no ambiente local de pesquisa."
        )
    return architecture.torch


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _batches(source: Iterable):
    for batch in source:
        if isinstance(batch, (tuple, list)):
            batch = batch[0]
        yield batch


def train_frame_autoencoder(
    model,
    train_batches: Iterable,
    validation_batches: Iterable,
    *,
    output_directory: str | Path,
    epochs: int = 1,
    learning_rate: float = 1e-4,
    seed: int = 42,
    device: str = "cpu",
) -> dict:
    """Train the spatial autoencoder and save a hashed state-dict checkpoint."""
    torch = _torch()
    if not isinstance(model, architecture.NeuralFrameAutoencoder):
        raise TypeError("model precisa ser NeuralFrameAutoencoder.")
    if not isinstance(epochs, int) or isinstance(epochs, bool) or epochs < 1:
        raise ValueError("epochs precisa ser inteiro positivo.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed precisa ser inteiro não negativo.")
    if not isinstance(learning_rate, (int, float)) or isinstance(learning_rate, bool) or learning_rate <= 0:
        raise ValueError("learning_rate precisa ser positivo.")
    if device not in {"cpu", "cuda"}:
        raise ValueError("device aceito: cpu ou cuda.")
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA foi solicitada, mas não está disponível localmente.")

    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    target_device = torch.device(device)
    model = model.to(target_device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(learning_rate))

    history = []
    for epoch in range(epochs):
        model.train()
        train_total = 0.0
        train_count = 0
        for batch in _batches(train_batches):
            if not isinstance(batch, torch.Tensor):
                raise TypeError("Cada lote de treino precisa ser tensor PyTorch.")
            batch = batch.to(target_device, dtype=torch.float32)
            optimizer.zero_grad(set_to_none=True)
            prediction = model(batch)
            loss = architecture.reconstruction_loss(prediction, batch)
            loss.backward()
            optimizer.step()
            train_total += float(loss.detach().cpu())
            train_count += 1
        if train_count == 0:
            raise ValueError("O conjunto de treino não forneceu nenhum lote.")

        model.eval()
        validation_total = 0.0
        validation_count = 0
        with torch.no_grad():
            for batch in _batches(validation_batches):
                if not isinstance(batch, torch.Tensor):
                    raise TypeError("Cada lote de validação precisa ser tensor PyTorch.")
                batch = batch.to(target_device, dtype=torch.float32)
                prediction = model(batch)
                loss = architecture.reconstruction_loss(prediction, batch)
                validation_total += float(loss.detach().cpu())
                validation_count += 1
        if validation_count == 0:
            raise ValueError("O conjunto de validação não forneceu nenhum lote.")
        history.append({
            "epoch": epoch + 1,
            "train_mse": train_total / train_count,
            "validation_mse": validation_total / validation_count,
        })

    root = Path(output_directory).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    checkpoint_path = root / "frame-autoencoder-state.pt"
    manifest_path = root / "frame-autoencoder-manifest.json"

    with tempfile.NamedTemporaryFile(dir=root, prefix=".checkpoint-", delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        # Pass an open binary stream on Windows: PyTorch's path-based zip writer
        # can reject temporary filenames created by tempfile on some installations.
        with temp_path.open("wb") as checkpoint_stream:
            torch.save(model.state_dict(), checkpoint_stream)
            checkpoint_stream.flush()
        os.replace(temp_path, checkpoint_path)
    finally:
        if temp_path.exists():
            temp_path.unlink()

    manifest = {
        "schema_version": 1,
        "model_id": "ge-first-party-frame-autoencoder",
        "model_version": "0.1.0",
        "architecture": "conv-frame-autoencoder",
        "checkpoint_file": checkpoint_path.name,
        "checkpoint_sha256": _sha256(checkpoint_path),
        "latent_channels": model.latent_channels,
        "base_channels": model.base_channels,
        "epochs": epochs,
        "learning_rate": float(learning_rate),
        "seed": seed,
        "device": str(target_device),
        "history": history,
        "scope": "spatial-frame-reconstruction-only",
        "video_generation_ready": False,
    }
    manifest_json = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    manifest_path.write_text(manifest_json, encoding="utf-8")
    return manifest
