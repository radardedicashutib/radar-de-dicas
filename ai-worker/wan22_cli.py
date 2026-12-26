"""Subprocess adapter for the official Wan2.2 TI2V-5B inference entrypoint.

This adapter invokes an already-installed, project-controlled Wan2.2 checkout.
It never downloads code or weights and never invokes a shell. Wan2.2's official
CLI saves an MP4 via --save_file; the worker then validates it downstream.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path


class Wan22CliError(RuntimeError):
    """Safe, non-sensitive Wan2.2 CLI failure."""


class Wan22CliPipeline:
    """Callable compatible with Wan22TI2V5BBackend's injected pipeline contract.

    The official CLI loads model weights for each invocation. This is a
    conservative MVP integration; a persistent in-process server can replace
    it later to avoid repeated model startup costs.
    """

    def __init__(
        self,
        *,
        repo_directory: str,
        python_executable: str = "python",
        timeout_seconds: int = 1800,
        frame_rate: int = 24,
        offload_model: bool = True,
    ):
        self.repo_directory = Path(repo_directory).expanduser().resolve()
        self.python_executable = python_executable
        self.timeout_seconds = timeout_seconds
        self.frame_rate = frame_rate
        self.offload_model = offload_model
        if not self.repo_directory.is_dir():
            raise ValueError("Diretório do código oficial Wan2.2 não encontrado.")
        if not (self.repo_directory / "generate.py").is_file():
            raise ValueError("O generate.py oficial do Wan2.2 não foi encontrado.")
        if not 60 <= timeout_seconds <= 7200:
            raise ValueError("Timeout Wan2.2 deve ficar entre 60 e 7200 segundos.")
        if not 1 <= frame_rate <= 60:
            raise ValueError("Taxa de quadros inválida.")

    def __call__(
        self,
        *,
        prompt: str,
        image: bytes,
        duration_seconds: int,
        width: int,
        height: int,
        seed: int | None,
        model_directory: str,
        device: str,
    ) -> bytes:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt obrigatório.")
        if not isinstance(image, bytes) or not image:
            raise ValueError("Imagem de referência obrigatória.")
        if not 2 <= duration_seconds <= 10:
            raise ValueError("Duração deve ficar entre 2 e 10 segundos.")
        if width <= 0 or height <= width:
            raise ValueError("A saída deve ser vertical.")
        if seed is not None and (not isinstance(seed, int) or seed < 0):
            raise ValueError("Seed inválida.")
        if not str(device).startswith("cuda"):
            raise ValueError("Wan2.2 TI2V-5B requer dispositivo CUDA para este worker.")
        checkpoint = Path(model_directory).expanduser().resolve()
        if not checkpoint.is_dir():
            raise ValueError("Diretório dos pesos Wan2.2 não encontrado.")

        # Wan2.2 TI2V uses 4n+1 frames. 704*1280 is the official portrait size;
        # downstream FFmpeg normalizes the clip to the worker's 576x1024 canvas.
        frame_count = max(49, round(duration_seconds * self.frame_rate / 4) * 4 + 1)
        with tempfile.TemporaryDirectory(prefix="wan22-job-") as temp_dir:
            work = Path(temp_dir)
            image_path = work / "reference.png"
            output_path = work / "generated.mp4"
            image_path.write_bytes(image)
            command = [
                self.python_executable,
                str(self.repo_directory / "generate.py"),
                "--task", "ti2v-5B",
                "--size", "704*1280",
                "--ckpt_dir", str(checkpoint),
                "--image", str(image_path),
                "--prompt", prompt.strip(),
                "--save_file", str(output_path),
                "--frame_num", str(frame_count),
                "--offload_model", "True" if self.offload_model else "False",
                "--convert_model_dtype",
                "--t5_cpu",
            ]
            if seed is not None:
                command.extend(["--base_seed", str(seed)])
            env = os.environ.copy()
            env.setdefault("CUDA_DEVICE_ORDER", "PCI_BUS_ID")
            try:
                subprocess.run(
                    command,
                    cwd=str(self.repo_directory),
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=self.timeout_seconds,
                    check=True,
                    shell=False,
                )
            except subprocess.TimeoutExpired:
                raise Wan22CliError("A geração Wan2.2 excedeu o tempo limite.") from None
            except (subprocess.CalledProcessError, OSError):
                raise Wan22CliError("A execução local Wan2.2 falhou; consulte o log privado do worker.") from None
            try:
                output = output_path.read_bytes()
            except OSError:
                raise Wan22CliError("Wan2.2 terminou sem produzir o arquivo MP4.") from None
            if len(output) < 16 or output[4:8] != b"ftyp":
                raise Wan22CliError("Wan2.2 produziu um arquivo que não é MP4 válido.")
            return output
