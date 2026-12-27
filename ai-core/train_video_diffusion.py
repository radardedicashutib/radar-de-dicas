"""Train and optionally persist the first-party latent video denoiser."""
from __future__ import annotations


def train_video_diffusion(
    model, train_batches, validation_batches, alpha_bars, *,
    epochs=1, learning_rate=1e-4, device="cpu",
    max_grad_norm=1.0, seed=42, output_directory=None,
):
    try:
        import torch
    except ImportError as exc:
        raise RuntimeError("PyTorch local é obrigatório para treinamento.") from exc
    from pathlib import Path
    from model_checkpoint_io import write_checkpoint_manifest
    from video_diffusion_objective import diffusion_epsilon_loss

    if not isinstance(epochs, int) or isinstance(epochs, bool) or epochs < 1:
        raise ValueError("epochs precisa ser inteiro positivo.")
    if learning_rate <= 0 or max_grad_norm <= 0:
        raise ValueError("learning_rate e max_grad_norm precisam ser positivos.")
    if device not in ("cpu", "cuda"):
        raise ValueError("device precisa ser cpu ou cuda.")
    if device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA não está disponível.")
    if not isinstance(alpha_bars, torch.Tensor) or alpha_bars.ndim != 1 or alpha_bars.numel() < 2:
        raise ValueError("alpha_bars precisa ser tensor unidimensional com ao menos dois passos.")
    if not bool(torch.isfinite(alpha_bars).all()) or bool((alpha_bars <= 0).any()) or bool((alpha_bars > 1).any()):
        raise ValueError("alpha_bars precisa conter valores finitos em (0, 1].")
    train_batches = list(train_batches)
    validation_batches = list(validation_batches)
    if not train_batches or not validation_batches:
        raise ValueError("treino e validação precisam conter lotes.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed precisa ser inteiro não negativo.")

    torch.manual_seed(seed)
    if device == "cuda":
        torch.cuda.manual_seed_all(seed)
    alpha_bars = alpha_bars.to(device)
    model = model.to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    generator = torch.Generator(device=device).manual_seed(seed)
    validation_generator = torch.Generator(device=device).manual_seed(seed + 1)
    history = []
    for epoch in range(epochs):
        model.train()
        train_losses = []
        for batch in train_batches:
            if not isinstance(batch, (tuple, list)) or len(batch) < 2:
                raise ValueError("cada lote precisa conter latente e condicionamento.")
            clean, condition = batch[:2]
            if not isinstance(clean, torch.Tensor) or not isinstance(condition, torch.Tensor):
                raise TypeError("latente e condicionamento precisam ser tensores PyTorch.")
            if clean.ndim != 5 or condition.ndim != 2 or clean.shape[0] != condition.shape[0]:
                raise ValueError("latente [B,C,T,H,W] e condição [B,D] incompatíveis.")
            if not bool(torch.isfinite(clean).all()) or not bool(torch.isfinite(condition).all()):
                raise ValueError("lote de treino contém NaN ou infinito.")
            clean = clean.to(device=device, dtype=torch.float32)
            condition = condition.to(device=device, dtype=torch.float32)
            ts = torch.randint(0, alpha_bars.numel(), (clean.shape[0],),
                               generator=generator, device=device)
            optimizer.zero_grad(set_to_none=True)
            loss = diffusion_epsilon_loss(model, clean, condition, alpha_bars, ts)
            if not bool(torch.isfinite(loss)):
                raise RuntimeError("loss de treinamento não finito.")
            loss.backward()
            grad_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), max_grad_norm)
            if not bool(torch.isfinite(grad_norm)):
                raise RuntimeError("gradientes não finitos; treinamento interrompido.")
            optimizer.step()
            train_losses.append(float(loss.detach().cpu()))
        model.eval()
        val_losses = []
        with torch.no_grad():
            for batch in validation_batches:
                if not isinstance(batch, (tuple, list)) or len(batch) < 2:
                    raise ValueError("cada lote precisa conter latente e condicionamento.")
                clean, condition = batch[:2]
                if not isinstance(clean, torch.Tensor) or not isinstance(condition, torch.Tensor):
                    raise TypeError("latente e condicionamento de validação precisam ser tensores PyTorch.")
                if clean.ndim != 5 or condition.ndim != 2 or clean.shape[0] != condition.shape[0]:
                    raise ValueError("latente e condição de validação incompatíveis.")
                if not bool(torch.isfinite(clean).all()) or not bool(torch.isfinite(condition).all()):
                    raise ValueError("lote de validação contém NaN ou infinito.")
                clean = clean.to(device=device, dtype=torch.float32)
                condition = condition.to(device=device, dtype=torch.float32)
                ts = torch.randint(0, alpha_bars.numel(), (clean.shape[0],), generator=validation_generator, device=device)
                noise = torch.randn(clean.shape, generator=validation_generator, device=device, dtype=clean.dtype)
                loss = diffusion_epsilon_loss(model, clean, condition, alpha_bars, ts, noise=noise)
                if not bool(torch.isfinite(loss)):
                    raise RuntimeError("loss de validação não finito.")
                val_losses.append(float(loss.cpu()))
        history.append({
            "epoch": epoch + 1,
            "train_epsilon_mse": sum(train_losses) / len(train_losses),
            "validation_epsilon_mse": sum(val_losses) / len(val_losses),
        })

    result = {
        "history": history,
        "scope": "latent-epsilon-diffusion",
        "trained_in_this_call": True,
        "video_generation_ready": False,
        "checkpoint_saved": False,
        "note": "A prontidão exige autoencoder, condicionadores e checkpoint compatíveis validados.",
    }
    if output_directory is not None:
        root = Path(output_directory).expanduser().resolve()
        root.mkdir(parents=True, exist_ok=True)
        checkpoint = root / "video-denoiser-state.pt"
        manifest = root / "video-denoiser-manifest.json"
        torch.save(model.state_dict(), checkpoint)
        metadata = write_checkpoint_manifest(
            checkpoint, manifest,
            model_id="ge-first-party-video-denoiser",
            model_version="0.1.0",
            architecture="video-conditioned-denoiser",
        )
        result.update({
            "checkpoint_saved": True,
            "checkpoint_path": str(checkpoint),
            "manifest_path": str(manifest),
            "checkpoint_sha256": metadata["sha256"],
        })
    return result
