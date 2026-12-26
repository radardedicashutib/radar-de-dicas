"""Tests for the injected Wan2.2 TI2V backend boundary."""
import struct
import tempfile
import unittest

from wan22_backend import Wan22BackendError, Wan22TI2V5BBackend


def make_mp4_ftyp(*, extended=False):
    payload = b"isom" + struct.pack(">I", 0) + b"mp42"
    if extended:
        return struct.pack(">I4sQ", 1, b"ftyp", 16 + len(payload)) + payload + b"mdat"
    return struct.pack(">I4s", 8 + len(payload), b"ftyp") + payload + b"mdat"


VALID_MP4 = make_mp4_ftyp()


class Wan22BackendTests(unittest.TestCase):
    def test_delegates_to_injected_local_pipeline_and_returns_mp4(self):
        calls = []

        def infer(**kwargs):
            calls.append(kwargs)
            return VALID_MP4

        with tempfile.TemporaryDirectory() as directory:
            backend = Wan22TI2V5BBackend(
                pipeline=infer,
                model_directory=directory,
                device="cuda:0",
            )
            output = backend.generate_video(
                prompt="Demonstração realista do produto",
                reference_image=b"image-bytes",
                duration_seconds=5,
                width=576,
                height=1024,
                seed=77,
            )

        self.assertEqual(output, VALID_MP4)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["image"], b"image-bytes")
        self.assertEqual(calls[0]["model_directory"], directory)
        self.assertEqual(calls[0]["device"], "cuda:0")

    def test_fails_closed_without_pipeline_or_model_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            backend = Wan22TI2V5BBackend(
                pipeline=None,
                model_directory=directory,
                device="cuda:0",
            )
            self.assertFalse(backend.ready)
            with self.assertRaises(Wan22BackendError):
                backend.generate_video(
                    prompt="Cena",
                    reference_image=b"image",
                    duration_seconds=5,
                    width=576,
                    height=1024,
                    seed=1,
                )

    def test_rejects_non_mp4_output(self):
        with tempfile.TemporaryDirectory() as directory:
            backend = Wan22TI2V5BBackend(
                pipeline=lambda **kwargs: b"not-a-video",
                model_directory=directory,
                device="cuda:0",
            )
            with self.assertRaises(Wan22BackendError):
                backend.generate_video(
                    prompt="Cena",
                    reference_image=b"image",
                    duration_seconds=5,
                    width=576,
                    height=1024,
                    seed=1,
                )

    def test_rejects_truncated_or_impossible_ftyp_box(self):
        invalid_outputs = [
            b"0000ftyp",  # header without the required brand fields
            struct.pack(">I4s", 1000, b"ftyp") + b"isom" + struct.pack(">I", 0),
            struct.pack(">I4s", 8, b"ftyp") + b"mdat",
            struct.pack(">I4sQ", 1, b"ftyp", 80) + b"isom" + struct.pack(">I", 0),
        ]
        for invalid in invalid_outputs:
            with self.subTest(invalid=invalid):
                with tempfile.TemporaryDirectory() as directory:
                    backend = Wan22TI2V5BBackend(
                        pipeline=lambda **kwargs: invalid,
                        model_directory=directory,
                        device="cuda:0",
                    )
                    with self.assertRaises(Wan22BackendError):
                        backend.generate_video(
                            prompt="Cena",
                            reference_image=b"image",
                            duration_seconds=5,
                            width=576,
                            height=1024,
                            seed=1,
                        )

    def test_accepts_extended_size_ftyp_box(self):
        with tempfile.TemporaryDirectory() as directory:
            backend = Wan22TI2V5BBackend(
                pipeline=lambda **kwargs: make_mp4_ftyp(extended=True),
                model_directory=directory,
                device="cuda:0",
            )
            output = backend.generate_video(
                prompt="Cena", reference_image=b"image",
                duration_seconds=5, width=576, height=1024, seed=1,
            )
        self.assertTrue(output[4:8] == b"ftyp")

    def test_rejects_invalid_duration_before_inference(self):
        called = []
        with tempfile.TemporaryDirectory() as directory:
            backend = Wan22TI2V5BBackend(
                pipeline=lambda **kwargs: called.append(kwargs) or VALID_MP4,
                model_directory=directory,
                device="cuda:0",
            )
            with self.assertRaises(ValueError):
                backend.generate_video(
                    prompt="Cena",
                    reference_image=b"image",
                    duration_seconds=11,
                    width=576,
                    height=1024,
                    seed=1,
                )
        self.assertEqual(called, [])


if __name__ == "__main__":
    unittest.main()
