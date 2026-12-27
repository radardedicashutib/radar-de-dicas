"""Validate a reproducible training configuration without importing ML frameworks."""
from dataclasses import dataclass

@dataclass(frozen=True)
class TrainingConfig:
    dataset_manifest: str
    output_directory: str
    seed: int = 2026
    epochs: int = 10
    batch_size: int = 1
    learning_rate: float = 0.0001
    precision: str = "fp32"

def validate_training_config(config: TrainingConfig) -> dict:
    if not config.dataset_manifest.strip() or not config.output_directory.strip():
        raise ValueError("Manifest do dataset e diretório de saída são obrigatórios.")
    if not isinstance(config.seed,int) or isinstance(config.seed,bool) or config.seed<0:
        raise ValueError("Seed de treino inválida.")
    if not 1<=config.epochs<=10000 or not 1<=config.batch_size<=256:
        raise ValueError("Épocas ou batch size fora do limite.")
    if not 0<config.learning_rate<=0.1:
        raise ValueError("Learning rate fora do limite.")
    if config.precision not in {"fp32","fp16","bf16"}:
        raise ValueError("Precisão de treino não permitida.")
    return {"valid":True,"seed":config.seed,"epochs":config.epochs,
            "batch_size":config.batch_size,"learning_rate":config.learning_rate,
            "precision":config.precision}
