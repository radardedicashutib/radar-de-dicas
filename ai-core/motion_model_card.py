"""Create a compact, explicit model card for a baseline experiment."""
from __future__ import annotations

from typing import Mapping


def build_motion_model_card(experiment: Mapping[str, object]) -> dict[str, object]:
    if experiment.get("training_kind") != "nearest_centroid_baseline":
        raise ValueError("Tipo de experimento não reconhecido.")
    validation = experiment.get("validation_metrics")
    test = experiment.get("test_metrics")
    counts = experiment.get("split_counts")
    if not isinstance(validation, dict) or not isinstance(test, dict) or not isinstance(counts, dict):
        raise ValueError("Relatórios de validação, teste e divisões são obrigatórios.")
    return {
        "model_name": "ROBO Motion Nearest-Centroid Baseline",
        "model_type": "classical_supervised_classifier",
        "intended_use": "Experimentos iniciais de classificação de movimento a partir de vetores 2D anotados.",
        "not_intended_for": [
            "geração de vídeo",
            "detecção automática de pessoas ou pontos em imagens",
            "decisões críticas ou uso sem validação humana",
        ],
        "data_splits": dict(counts),
        "validation_accuracy": validation.get("accuracy"),
        "test_accuracy": test.get("accuracy"),
        "test_macro_f1": test.get("macro_f1"),
        "limitations": [
            "Depende de coordenadas e rótulos fornecidos externamente.",
            "Não representa um modelo neural nem generativo.",
            "Resultados só são representativos se os grupos de origem estiverem separados corretamente.",
        ],
    }
