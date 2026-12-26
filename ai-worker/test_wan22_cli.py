"""Tests for the official Wan2.2 CLI adapter without requiring a GPU."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from wan22_cli import Wan22CliError, Wan22CliPipeline


def valid_mp4():
    return (16).to_bytes(4, "big") + b"ftyp" + b"isom" + (0).to_bytes(4, "big")


class Wan22CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "generate.py").write_text("# official entrypoint")
        self.weights = self.root / "weights"
        self.weights.mkdir()
        self.pipeline = Wan22CliPipeline(
            repo_directory=str(self.root), timeout_seconds=120
        )

    @patch("wan22_cli.subprocess.run")
    def test_invokes_official_ti2v_cli_without_shell_and_returns_mp4(self, run):
        def execute(command, **kwargs):
            output = Path(command[command.index("--save_file") + 1])
            output.write_bytes(valid_mp4())
            return Mock(returncode=0)
        run.side_effect = execute
        result = self.pipeline(
            prompt="Vídeo realista do produto", image=b"png-bytes",
            duration_seconds=5, width=576, height=1024, seed=123,
            model_directory=str(self.weights), device="cuda:0",
        )
        self.assertEqual(result, valid_mp4())
        args, kwargs = run.call_args
        self.assertIn("--task", args[0])
        self.assertEqual(args[0][args[0].index("--task") + 1], "ti2v-5B")
        self.assertEqual(args[0][args[0].index("--size") + 1], "704*1280")
        self.assertEqual(args[0][args[0].index("--base_seed") + 1], "123")
        self.assertEqual(args[0][args[0].index("--image") + 1].split("/")[-1], "reference.png")
        self.assertEqual(args[0][args[0].index("--prompt") + 1], "Vídeo realista do produto")
        frame_count = int(args[0][args[0].index("--frame_num") + 1])
        self.assertEqual((frame_count - 1) % 4, 0)
        self.assertIn("--convert_model_dtype", args[0])
        self.assertIn("--t5_cpu", args[0])
        self.assertEqual(args[0][args[0].index("--offload_model") + 1], "True")
        self.assertFalse(kwargs["shell"])
        self.assertTrue(kwargs["check"])
        self.assertEqual(kwargs["stdin"], -3)

    @patch("wan22_cli.subprocess.run")
    def test_rejects_cli_failure_without_exposing_stderr(self, run):
        import subprocess
        run.side_effect = subprocess.CalledProcessError(1, ["python"])
        with self.assertRaises(Wan22CliError):
            self.pipeline(
                prompt="Cena", image=b"image", duration_seconds=2,
                width=576, height=1024, seed=1,
                model_directory=str(self.weights), device="cuda:0",
            )

    @patch("wan22_cli.subprocess.run")
    def test_rejects_non_mp4_output(self, run):
        def execute(command, **kwargs):
            Path(command[command.index("--save_file") + 1]).write_bytes(b"not mp4")
        run.side_effect = execute
        with self.assertRaises(Wan22CliError):
            self.pipeline(
                prompt="Cena", image=b"image", duration_seconds=2,
                width=576, height=1024, seed=1,
                model_directory=str(self.weights), device="cuda:0",
            )

    def test_requires_official_checkout_and_checkpoint(self):
        with self.assertRaises(ValueError):
            Wan22CliPipeline(repo_directory=str(self.root / "missing"))
        with self.assertRaises(ValueError):
            self.pipeline(
                prompt="Cena", image=b"image", duration_seconds=2,
                width=576, height=1024, seed=1,
                model_directory=str(self.root / "missing"), device="cuda:0",
            )


if __name__ == "__main__":
    unittest.main()
