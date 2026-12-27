"""Compose first-party text/image encoders into the video denoiser condition."""
from __future__ import annotations

try:
    from torch import nn
except ImportError:  # pragma: no cover
    nn = None


def build_product_conditioning_runtime(*, vocab_size, text_dim=128, image_dim=128,
                                       condition_dim=256, max_length=128):
    from neural_text_encoder import build_text_encoder
    from reference_image_encoder import build_reference_image_encoder
    from video_conditioning_encoder import build_video_conditioning_encoder

    text = build_text_encoder(vocab_size, dim=text_dim, max_length=max_length)
    image = build_reference_image_encoder(embedding_dim=image_dim)
    fusion = build_video_conditioning_encoder(text_dim, image_dim, condition_dim)
    return ProductConditioningRuntime(text, image, fusion)


class ProductConditioningRuntime(nn.Module if nn is not None else object):
    """Registered PyTorch module for trainable text/image conditioning."""

    def __init__(self, text_encoder, image_encoder, fusion):
        if nn is None:
            raise RuntimeError("PyTorch não instalado.")
        super().__init__()
        if text_encoder is None or image_encoder is None or fusion is None:
            raise ValueError("text_encoder, image_encoder e fusion são obrigatórios.")
        self.text_encoder = text_encoder
        self.image_encoder = image_encoder
        self.fusion = fusion

    def forward(self, token_ids, product_image):
        text_vector = self.text_encoder(token_ids)
        image_vector = self.image_encoder(product_image)
        return self.fusion(text_vector, image_vector)
