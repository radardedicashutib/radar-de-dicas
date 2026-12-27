import unittest

import neural_clip_autoencoder as clip_model


class NeuralClipAutoencoderTests(unittest.TestCase):
    def test_optional_dependency_failure_is_explicit(self):
        if clip_model.torch is not None:
            self.skipTest("PyTorch disponível; os testes de tensor são executados.")
        with self.assertRaises(clip_model.NeuralDependencyMissing):
            clip_model.build_clip_autoencoder()

    @unittest.skipIf(clip_model.torch is None, "PyTorch é dependência opcional.")
    def test_reconstructs_clip_shape_and_valid_range(self):
        torch = clip_model.torch
        model = clip_model.build_clip_autoencoder(latent_channels=16, base_channels=16)
        clips = torch.rand(1, 3, 4, 32, 40)
        output = model(clips)
        self.assertEqual(tuple(output.shape), tuple(clips.shape))
        self.assertTrue(bool((output >= 0).all()))
        self.assertTrue(bool((output <= 1).all()))
        self.assertTrue(bool(torch.isfinite(clip_model.clip_reconstruction_loss(output, clips))))

    @unittest.skipIf(clip_model.torch is None, "PyTorch é dependência opcional.")
    def test_rejects_bad_clip_shape(self):
        torch = clip_model.torch
        model = clip_model.build_clip_autoencoder(latent_channels=16, base_channels=16)
        with self.assertRaises(ValueError):
            model(torch.rand(1, 3, 4, 30, 40))
        with self.assertRaises(ValueError):
            model(torch.rand(1, 1, 4, 32, 40))


    @unittest.skipIf(clip_model.torch is None, "PyTorch é dependência opcional.")
    def test_training_can_save_verified_local_checkpoint(self):
        import tempfile
        from pathlib import Path
        from model_checkpoint_io import verify_checkpoint
        from video_clip_training import train_clip_autoencoder
        torch = clip_model.torch
        model = clip_model.build_clip_autoencoder(latent_channels=16, base_channels=16)
        clips = torch.rand(1, 3, 2, 16, 16)
        with tempfile.TemporaryDirectory() as directory:
            result = train_clip_autoencoder(model, [clips], [clips], epochs=1, output_directory=directory)
            self.assertTrue(result["checkpoint_saved"])
            self.assertTrue(verify_checkpoint(Path(result["checkpoint_path"]), Path(result["manifest_path"])))
            self.assertFalse(result["video_generation_ready"])


if __name__ == "__main__":
    unittest.main()
