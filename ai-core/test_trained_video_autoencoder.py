import json
import tempfile
import unittest
from pathlib import Path

import neural_frame_autoencoder as architecture
from trained_video_autoencoder import load_trained_video_autoencoder
from video_checkpoint_loader import CheckpointRejected


@unittest.skipIf(architecture.torch is None, "PyTorch opcional não instalado")
class TrainedVideoAutoencoderTests(unittest.TestCase):
    def test_loads_verified_checkpoint_and_exposes_5d_contract(self):
        torch = architecture.torch
        source = architecture.build_autoencoder(latent_channels=16, base_channels=16)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            checkpoint = root / "frame-autoencoder-state.pt"
            manifest = root / "frame-autoencoder-manifest.json"
            torch.save(source.state_dict(), checkpoint)
            import hashlib
            digest = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
            manifest.write_text(json.dumps({
                "checkpoint_file": checkpoint.name,
                "checkpoint_sha256": digest,
            }), encoding="utf-8")
            model = load_trained_video_autoencoder(
                checkpoint, manifest, latent_channels=16, base_channels=16
            )
            clip = torch.rand(1, 3, 2, 64, 64)
            with torch.no_grad():
                latent = model.encode(clip)
                decoded = model.decode(latent)
            self.assertEqual(tuple(latent.shape), (1, 16, 2, 8, 8))
            self.assertEqual(tuple(decoded.shape), (1, 3, 2, 64, 64))

    def test_rejects_checkpoint_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            checkpoint = root / "weights.pt"
            manifest = root / "manifest.json"
            checkpoint.write_bytes(b"not-a-valid-checkpoint")
            manifest.write_text(json.dumps({
                "checkpoint_file": checkpoint.name,
                "checkpoint_sha256": "0" * 64,
            }), encoding="utf-8")
            with self.assertRaises(CheckpointRejected):
                load_trained_video_autoencoder(
                    checkpoint, manifest, latent_channels=16, base_channels=16
                )


if __name__ == "__main__":
    unittest.main()
