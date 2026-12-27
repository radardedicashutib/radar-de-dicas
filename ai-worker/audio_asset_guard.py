"""Check audio container signatures before local FFmpeg receives an asset."""
from pathlib import Path

SIGNATURES = {
    "wav": (b"RIFF", 0),
    "mp3": (b"ID3", 0),
    "flac": (b"fLaC", 0),
    "ogg": (b"OggS", 0),
    "mp4_audio": (b"ftyp", 4),
}

def inspect_audio_asset(content: bytes, *, max_bytes: int = 30 * 1024 * 1024) -> dict:
    if not isinstance(content, bytes) or not content or len(content) > max_bytes:
        raise ValueError("Arquivo de áudio vazio ou acima do limite.")
    detected = next((name for name, (magic, offset) in SIGNATURES.items()
                     if content[offset:offset+len(magic)] == magic), None)
    if detected is None:
        raise ValueError("Formato de áudio não reconhecido.")
    if detected == "wav" and content[8:12] != b"WAVE":
        raise ValueError("Cabeçalho WAV inválido.")
    return {"format": detected, "size_bytes": len(content), "recognized": True}
