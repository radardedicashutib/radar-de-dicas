"""Build validated SubRip captions from timed Brazilian Portuguese text."""
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Caption:
    start_seconds: float
    end_seconds: float
    text: str


def _stamp(seconds: float) -> str:
    millis=round(seconds*1000)
    hours,millis=divmod(millis,3600000)
    minutes,millis=divmod(millis,60000)
    whole,millis=divmod(millis,1000)
    return f"{hours:02d}:{minutes:02d}:{whole:02d},{millis:03d}"


def build_srt(captions: Iterable[Caption], *, max_chars: int = 120) -> str:
    rows=list(captions)
    if not rows: raise ValueError("Informe ao menos uma legenda.")
    blocks=[]; previous_end=0.0
    for index,item in enumerate(rows,1):
        text=item.text.strip()
        if not text or len(text)>max_chars: raise ValueError("Texto de legenda vazio ou longo demais.")
        if item.start_seconds < previous_end or item.end_seconds <= item.start_seconds:
            raise ValueError("Tempos de legenda inválidos ou sobrepostos.")
        blocks.append(f"{index}\\n{_stamp(item.start_seconds)} --> {_stamp(item.end_seconds)}\\n{text}")
        previous_end=item.end_seconds
    return "\\n\\n".join(blocks)+"\\n"
