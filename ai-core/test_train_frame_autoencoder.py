import tempfile
import unittest
from pathlib import Path

import neural_frame_autoencoder as architecture
from train_frame_autoencoder import train_frame_autoencoder


class FrameAutoencoderTrainingTests(unittest.TestCase):
    def test_missing_optional_dependency_is_reported(self):
        if architecture.torch is not None:
            self.skipTest("PyTorch disponível; os testes de treino serão executados.")
        with self.assertRaises(architecture.NeuralDependencyMissing):
            train_frame_autoencoder(None, [], [], output_directory="unused")

    @unittest.skipIf(architecture.torch is None, "PyTorch é dependência opcional.")
    def test_trains_and_writes_hashed_local_checkpoint(self):
        torch = architecture.torch
        model = architecture.build_autoencoder(latent_channels=16, base_channels=16)
        train = [torch.rand(1, 3, 32, 32)]
        validation = [torch.rand(1, 3, 32, 32)]
        with tempfile.TemporaryDirectory() as directory:
            manifest = train_frame_autoencoder(
                model, train, validation, output_directory=directory,
                epochs=1, seed=7,
            )
            checkpoint = Path(directory) / manifest["checkpoint_file"]
            self.assertTrue(checkpoint.is_file())
            self.assertEqual(len(manifest["checkpoint_sha256"]), 64)
            self.assertFalse(manifest["video_generation_ready"])
            self.assertEqual(len(manifest["history"]), 1)

    @unittest.skipIf(architecture.torch is None, "PyTorch é dependência opcional.")
    def test_rejects_empty_validation_data(self):
        torch = architecture.torch
        model = architecture.build_autoencoder(latent_channels=16, base_channels=16)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                train_frame_autoencoder(
                    model, [torch.rand(1, 3, 32, 32)], [],
                    output_directory=directory, epochs=1,
                )


if __name__ == "__main__":
    unittest.main()
