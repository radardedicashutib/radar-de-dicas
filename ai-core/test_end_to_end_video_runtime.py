import unittest
from end_to_end_video_runtime import generate_local_mp4


class EndToEndVideoRuntimeTests(unittest.TestCase):
    def test_blocks_unverified_checkpoint_before_touching_runtime(self):
        with self.assertRaisesRegex(RuntimeError, "checkpoint não verificado"):
            generate_local_mp4(
                denoiser=object(),
                condition=object(),
                latent_shape=(1, 1, 2, 2, 2),
                alpha_bars=object(),
                checkpoint_verified=False,
                autoencoder=object(),
                frame_directory="/tmp/should-not-be-created",
                output_path="/tmp/should-not-be-created.mp4",
            )


    def test_rejects_invalid_render_parameters_before_runtime(self):
        class Condition:
            shape = (1, 16)
        with self.assertRaisesRegex(ValueError, "fps"):
            generate_local_mp4(
                denoiser=object(), condition=Condition(),
                latent_shape=(1, 64, 2, 2, 2), alpha_bars=object(),
                checkpoint_verified=True, autoencoder=object(),
                frame_directory="/tmp/should-not-be-created",
                output_path="/tmp/should-not-be-created.mp4", fps=0,
            )

    def test_rejects_invalid_latent_dimensions_before_runtime(self):
        class Condition:
            shape = (1, 16)
        with self.assertRaisesRegex(ValueError, "cinco dimensões"):
            generate_local_mp4(
                denoiser=object(), condition=Condition(),
                latent_shape=(1, 64, 0, 2, 2), alpha_bars=object(),
                checkpoint_verified=True, autoencoder=object(),
                frame_directory="/tmp/should-not-be-created",
                output_path="/tmp/should-not-be-created.mp4",
            )

    def test_rejects_latent_channel_mismatch_before_runtime(self):
        class Denoiser:
            latent_channels = 32
            condition_dim = 16
        class Autoencoder:
            latent_channels = 64
        class Condition:
            shape = (1, 16)
        with self.assertRaisesRegex(ValueError, "canais do denoiser"):
            generate_local_mp4(
                denoiser=Denoiser(),
                condition=Condition(),
                latent_shape=(1, 64, 2, 2, 2),
                alpha_bars=object(),
                checkpoint_verified=True,
                autoencoder=Autoencoder(),
                frame_directory="/tmp/should-not-be-created",
                output_path="/tmp/should-not-be-created.mp4",
            )


if __name__ == "__main__":
    unittest.main()
