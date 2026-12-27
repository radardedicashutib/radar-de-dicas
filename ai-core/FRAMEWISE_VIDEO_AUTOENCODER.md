# Framewise video autoencoder bridge

The first-party spatial autoencoder currently encodes individual RGB frames as
4D tensors. The diffusion runtime uses 5D video latents
`[B,C,T,H,W]`. `FramewiseVideoAutoencoder` bridges these contracts by
flattening batch and time, applying the existing 2D encoder/decoder per frame,
and restoring the video layout.

This is an integration bridge only. It does **not** learn temporal motion,
does not make independently decoded frames temporally coherent, and does not
prove the model can generate a useful video. The autoencoder must still be
trained and loaded from a locally verified checkpoint. The denoiser must use
the same latent channel count and spatial scale. Full generation remains gated
until trained checkpoints, authorized data, compute validation, and a real MP4
quality test are available.

No external model weights, hosted inference, paid service, or automatic
downloads are used.
