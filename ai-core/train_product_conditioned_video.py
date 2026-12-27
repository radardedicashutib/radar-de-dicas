"""Train the complete first-party text/image-conditioned latent video denoiser.

The clip autoencoder is frozen and must have a verified local checkpoint. The
text/image encoders, fusion network and temporal denoiser are optimized together.
Batches are (rgb_clips, token_ids, product_reference_images); tensors are prepared
locally from an audited, consented dataset. No downloads or hosted services occur.
"""
from __future__ import annotations


def train_product_conditioned_video(
    model, autoencoder, train_batches, validation_batches, alpha_bars, *,
    autoencoder_checkpoint, autoencoder_manifest, dataset_manifest, epochs=1, learning_rate=1e-4,
    device="cpu", max_grad_norm=1.0, seed=42, output_directory=None,
):
    try:
        import torch
    except ImportError as exc:
        raise RuntimeError("PyTorch local é obrigatório para treinamento.") from exc
    from pathlib import Path
    from model_checkpoint_io import write_checkpoint_manifest
    from video_checkpoint_loader import load_verified_state_dict
    from authorized_video_training_data import validate_authorized_video_training_manifest
    from video_diffusion_objective import diffusion_epsilon_loss

    dataset_report = validate_authorized_video_training_manifest(dataset_manifest)
    if not isinstance(epochs, int) or isinstance(epochs, bool) or epochs < 1:
        raise ValueError("epochs precisa ser inteiro positivo.")
    if learning_rate <= 0 or max_grad_norm <= 0:
        raise ValueError("learning_rate e max_grad_norm precisam ser positivos.")
    if device not in ("cpu", "cuda") or (device == "cuda" and not torch.cuda.is_available()):
        raise RuntimeError("dispositivo local solicitado indisponível.")
    if not isinstance(alpha_bars, torch.Tensor) or alpha_bars.ndim != 1 or alpha_bars.numel() < 2:
        raise ValueError("alpha_bars inválido.")
    if not bool(torch.isfinite(alpha_bars).all()) or bool((alpha_bars <= 0).any()) or bool((alpha_bars > 1).any()):
        raise ValueError("alpha_bars precisa estar em (0,1].")
    train_batches, validation_batches = list(train_batches), list(validation_batches)
    if not train_batches or not validation_batches:
        raise ValueError("treino e validação precisam conter lotes.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed inválida.")

    autoencoder = autoencoder.to(device)
    load_verified_state_dict(autoencoder, autoencoder_checkpoint, autoencoder_manifest, device=device)
    autoencoder.eval()
    from video_latent_compatibility import validate_clip_latent_compatibility
    first_batch = train_batches[0]
    if not isinstance(first_batch, (tuple, list)) or len(first_batch) != 3:
        raise ValueError("primeiro lote precisa ser (clipes, tokens, referência).")
    if not all(isinstance(item, torch.Tensor) for item in first_batch):
        raise TypeError("todos os itens do primeiro lote precisam ser tensores.")
    first_clips = first_batch[0]
    if first_clips.ndim != 5 or first_clips.shape[1] != 3:
        raise ValueError("primeiro lote precisa conter clipes RGB [B,3,T,H,W].")
    if not bool(torch.isfinite(first_clips).all()) or bool((first_clips < 0).any()) or bool((first_clips > 1).any()):
        raise ValueError("clipes do primeiro lote precisam ser finitos e estar em [0,1].")
    compatibility_report = validate_clip_latent_compatibility(autoencoder, first_clips.to(device, dtype=torch.float32))
    for parameter in autoencoder.parameters():
        parameter.requires_grad_(False)
    model = model.to(device)
    model_channels = getattr(model.denoiser, "latent_channels", None)
    autoencoder_channels = getattr(autoencoder, "latent_channels", None)
    if model_channels is not None and autoencoder_channels is not None and model_channels != autoencoder_channels:
        raise ValueError("canais latentes do denoiser e autoencoder não coincidem.")
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    alpha_bars = alpha_bars.to(device)
    generator = torch.Generator(device=device).manual_seed(seed)
    validation_generator = torch.Generator(device=device).manual_seed(seed + 1)
    history = []

    def prepare(batch):
        if not isinstance(batch, (tuple, list)) or len(batch) != 3:
            raise ValueError("cada lote precisa ser (clipes RGB, token_ids, imagem de referência).")
        clips, tokens, reference = batch
        if not all(isinstance(x, torch.Tensor) for x in batch):
            raise TypeError("todos os itens do lote precisam ser tensores.")
        if clips.ndim != 5 or clips.shape[1] != 3 or tokens.ndim != 2 or reference.ndim != 4 or reference.shape[1] != 3:
            raise ValueError("formatos esperados: clipes [B,3,T,H,W], tokens [B,L], referência [B,3,H,W].")
        if clips.shape[0] != tokens.shape[0] or clips.shape[0] != reference.shape[0]:
            raise ValueError("clipes, tokens e referências precisam ter o mesmo lote.")
        clips, tokens, reference = clips.to(device, dtype=torch.float32), tokens.to(device, dtype=torch.long), reference.to(device, dtype=torch.float32)
        if not all(bool(torch.isfinite(x).all()) for x in (clips, reference)):
            raise ValueError("mídia contém NaN ou infinito.")
        if bool((clips < 0).any()) or bool((clips > 1).any()) or bool((reference < 0).any()) or bool((reference > 1).any()):
            raise ValueError("clipes e referências precisam estar em [0,1].")
        with torch.no_grad():
            latent = autoencoder.encode(clips)
        if latent.ndim != 5 or latent.shape[1] != model_channels:
            raise ValueError("latentes codificados incompatíveis com o denoiser.")
        return latent, tokens, reference

    for epoch in range(epochs):
        model.train()
        train_losses = []
        for batch in train_batches:
            latent, tokens, reference = prepare(batch)
            timesteps = torch.randint(0, alpha_bars.numel(), (latent.shape[0],), generator=generator, device=device)
            optimizer.zero_grad(set_to_none=True)
            def predictor(noisy, _condition, ts):
                return model(noisy, tokens, reference, ts)
            loss = diffusion_epsilon_loss(predictor, latent, torch.zeros(latent.shape[0], 1, device=device), alpha_bars, timesteps)
            if not bool(torch.isfinite(loss)):
                raise RuntimeError("loss de treino não finito.")
            loss.backward()
            grad_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), max_grad_norm)
            if not bool(torch.isfinite(grad_norm)):
                raise RuntimeError("gradientes não finitos.")
            optimizer.step()
            train_losses.append(float(loss.detach().cpu()))
        model.eval()
        validation_losses = []
        with torch.no_grad():
            for batch in validation_batches:
                latent, tokens, reference = prepare(batch)
                timesteps = torch.randint(0, alpha_bars.numel(), (latent.shape[0],), generator=validation_generator, device=device)
                noise = torch.randn(latent.shape, generator=validation_generator, device=device)
                a = alpha_bars[timesteps].view(-1, 1, 1, 1, 1).to(latent.dtype)
                noisy = a.sqrt() * latent + (1 - a).clamp_min(0).sqrt() * noise
                predicted = model(noisy, tokens, reference, timesteps)
                validation_losses.append(float(torch.nn.functional.mse_loss(predicted, noise).cpu()))
        if not train_losses or not validation_losses:
            raise ValueError("lotes vazios após validação.")
        history.append({"epoch": epoch + 1, "train_epsilon_mse": sum(train_losses)/len(train_losses), "validation_epsilon_mse": sum(validation_losses)/len(validation_losses)})

    result = {"history": history, "scope": "joint-product-text-latent-video-diffusion", "trained_in_this_call": True, "video_generation_ready": False, "autoencoder_frozen": True, "dataset_preflight": dataset_report, "latent_compatibility": compatibility_report}
    if output_directory is not None:
        root = Path(output_directory).expanduser().resolve()
        root.mkdir(parents=True, exist_ok=True)
        checkpoint, manifest = root / "product-video-model.pt", root / "product-video-model-manifest.json"
        torch.save(model.state_dict(), checkpoint)
        metadata = write_checkpoint_manifest(checkpoint, manifest, model_id="ge-product-conditioned-video", model_version="0.1.0", architecture="product-text-temporal-latent-denoiser")
        result.update({"checkpoint_saved": True, "checkpoint_path": str(checkpoint), "manifest_path": str(manifest), "checkpoint_sha256": metadata["sha256"]})
    return result
