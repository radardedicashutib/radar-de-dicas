"""Validate aligned training batches without loading tensor frameworks."""
from __future__ import annotations

import math


def validate_training_batch(*, clips, token_ids, reference_hashes):
    if not isinstance(clips, (list, tuple)) or not clips:
        raise ValueError("clips precisa ser uma sequência não vazia.")
    if not isinstance(token_ids, (list, tuple)) or not isinstance(reference_hashes, (list, tuple)):
        raise TypeError("tokens e hashes precisam ser sequências.")
    size = len(clips)
    if len(token_ids) != size or len(reference_hashes) != size:
        raise ValueError("lotes precisam ter mesmo tamanho não nulo.")
    if any(clip is None for clip in clips):
        raise ValueError("clipe ausente no lote.")
    lengths = []
    for row in token_ids:
        if not isinstance(row, (list, tuple)) or not row:
            raise ValueError("tokens inválidos.")
        if any(isinstance(token, bool) or not isinstance(token, int) or token < 0 for token in row):
            raise ValueError("IDs de token inválidos.")
        lengths.append(len(row))
    for digest in reference_hashes:
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(char not in "0123456789abcdef" for char in digest)
        ):
            raise ValueError("hash inválido.")
    return {"batch_size": size, "sequence_lengths": lengths}
