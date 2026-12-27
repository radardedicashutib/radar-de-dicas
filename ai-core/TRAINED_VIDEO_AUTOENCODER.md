# Loading the trained spatial decoder

`trained_video_autoencoder.load_trained_video_autoencoder` builds the
project-owned frame autoencoder, verifies the local checkpoint manifest SHA-256,
loads the state dict with the safe loader, and wraps it in the 5D video adapter.

This connects a **trained spatial decoder** to the existing latent-video decode
interface. It does not train the temporal denoiser, create temporal coherence,
or certify generative quality. Checkpoint channel count and architecture must
match the trained manifest/configuration. No network download or hosted model
is used.
