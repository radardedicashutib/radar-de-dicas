"""Small deterministic nearest-centroid motion classifier baseline.

This is a transparent research baseline, not a generative model.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Iterable, Mapping


class NearestCentroidMotionModel:
    def __init__(self) -> None:
        self.centroids: dict[str, tuple[float, ...]] = {}
        self.feature_size = 0

    def fit(self, examples: Iterable[Mapping[str, object]]) -> "NearestCentroidMotionModel":
        rows = list(examples)
        if not rows:
            raise ValueError("É necessário fornecer exemplos de treino.")
        grouped: dict[str, list[tuple[float, ...]]] = defaultdict(list)
        size: int | None = None
        for row in rows:
            label, vector = row.get("label"), row.get("features")
            if not isinstance(label, str) or not label.strip():
                raise ValueError("Rótulo de treino inválido.")
            if not isinstance(vector, (list, tuple)) or not vector:
                raise ValueError("Vetor de treino inválido.")
            values = tuple(float(v) for v in vector)
            if any(not math.isfinite(v) for v in values):
                raise ValueError("Vetor contém valor não finito.")
            if size is None:
                size = len(values)
            if len(values) != size:
                raise ValueError("Todos os vetores precisam ter o mesmo tamanho.")
            grouped[label].append(values)
        self.feature_size = size or 0
        self.centroids = {
            label: tuple(sum(row[i] for row in vectors) / len(vectors)
                         for i in range(self.feature_size))
            for label, vectors in sorted(grouped.items())
        }
        return self

    def predict_one(self, features: Iterable[float]) -> str:
        if not self.centroids:
            raise RuntimeError("O modelo ainda não foi treinado.")
        vector = tuple(float(v) for v in features)
        if len(vector) != self.feature_size or any(not math.isfinite(v) for v in vector):
            raise ValueError("Vetor de previsão incompatível.")
        return min(
            self.centroids,
            key=lambda label: (sum((a - b) ** 2 for a, b in zip(vector, self.centroids[label])), label),
        )

    def predict(self, examples: Iterable[Mapping[str, object]]) -> list[str]:
        return [self.predict_one(row["features"]) for row in examples]
