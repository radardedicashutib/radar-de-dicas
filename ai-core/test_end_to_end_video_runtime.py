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


if __name__ == "__main__":
    unittest.main()
