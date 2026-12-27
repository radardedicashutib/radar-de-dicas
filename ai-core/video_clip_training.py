"""Local training loop for first-party 3D clip autoencoder reconstruction."""
from __future__ import annotations


def train_clip_autoencoder(model, train_batches, validation_batches, *, epochs=1,
                           learning_rate=1e-4, device="cpu", output_directory=None,
                           seed=42):
    if not isinstance(epochs, int) or isinstance(epochs, bool) or epochs < 1 or learning_rate <= 0:
        raise ValueError("epochs e learning_rate precisam ser positivos.")
    import neural_clip_autoencoder as arch
    if arch.torch is None:
        raise arch.NeuralDependencyMissing("PyTorch não instalado.")
    torch = arch.torch
    from pathlib import Path
    from model_checkpoint_io import write_checkpoint_manifest
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA não disponível.")
    if device not in ("cpu", "cuda"):
        raise ValueError("device inválido.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed inválida.")
    train_batches, validation_batches = list(train_batches), list(validation_batches)
    if not train_batches or not validation_batches:
        raise ValueError("treino e validação precisam conter lotes.")
    torch.manual_seed(seed)
    if device == "cuda":
        torch.cuda.manual_seed_all(seed)
    model = model.to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    history = []
    for epoch in range(epochs):
        model.train()
        train_losses = []
        for batch in train_batches:
            if isinstance(batch, (tuple, list)):
                batch = batch[0]
            if not isinstance(batch, torch.Tensor):
                raise TypeError("lote precisa ser tensor PyTorch.")
            batch = batch.to(device, dtype=torch.float32)
            optimizer.zero_grad(set_to_none=True)
            loss = arch.clip_reconstruction_loss(model(batch), batch)
            if not bool(torch.isfinite(loss)):
                raise RuntimeError("loss de reconstrução não finito.")
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            if not bool(torch.isfinite(norm)):
                raise RuntimeError("gradientes não finitos.")
            optimizer.step()
            train_losses.append(float(loss.detach().cpu()))
        model.eval()
        validation_losses = []
        with torch.no_grad():
            for batch in validation_batches:
                if isinstance(batch, (tuple, list)):
                    batch = batch[0]
                if not isinstance(batch, torch.Tensor):
                    raise TypeError("lote de validação precisa ser tensor PyTorch.")
                batch = batch.to(device, dtype=torch.float32)
                validation_losses.append(float(arch.clip_reconstruction_loss(model(batch), batch).cpu()))
        if not train_losses or not validation_losses:
            raise ValueError("treino e validação precisam conter lotes.")
        history.append({"epoch": epoch + 1, "train_mse": sum(train_losses)/len(train_losses),
                        "validation_mse": sum(validation_losses)/len(validation_losses)})
    result = {"history": history, "scope": "clip-reconstruction-only",
              "trained_in_this_call": True, "video_generation_ready": False,
              "checkpoint_saved": False}
    if output_directory is not None:
        root = Path(output_directory).expanduser().resolve()
        root.mkdir(parents=True, exist_ok=True)
        checkpoint, manifest = root / "clip-autoencoder-state.pt", root / "clip-autoencoder-manifest.json"
        torch.save(model.state_dict(), checkpoint)
        metadata = write_checkpoint_manifest(
            checkpoint, manifest, model_id="ge-first-party-clip-autoencoder",
            model_version="0.1.0", architecture="3d-rgb-clip-autoencoder",
        )
        result.update({"checkpoint_saved": True, "checkpoint_path": str(checkpoint),
                       "manifest_path": str(manifest), "checkpoint_sha256": metadata["sha256"]})
    return result
