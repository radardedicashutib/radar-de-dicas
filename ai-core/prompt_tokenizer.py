"""Deterministic UTF-8 tokenizer for the project's future Portuguese text encoder.

This is tokenization only; it does not understand language or create embeddings.
"""
from __future__ import annotations
import re
TOKEN_RE = re.compile(r"[a-zà-ÿ0-9]+|[^\w\s]", re.IGNORECASE)
def tokenize(text: str) -> list[str]:
    if not isinstance(text, str): raise TypeError("text precisa ser string.")
    return [m.group(0).lower() for m in TOKEN_RE.finditer(text)]
