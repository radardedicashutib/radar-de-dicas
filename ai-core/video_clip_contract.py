"""Strict tensor-independent contract for training clips."""
from __future__ import annotations
from dataclasses import dataclass
@dataclass(frozen=True)
class VideoClipSpec:
    frames:int
    width:int
    height:int
    fps:float
    channels:int=3
def validate_clip_spec(s):
    if not isinstance(s,VideoClipSpec): raise TypeError("spec inválida.")
    if s.frames<2 or s.width<8 or s.height<8 or s.channels!=3 or s.fps<=0: raise ValueError("dimensões/FPS inválidos.")
    if not (s.width*16==s.height*9 or s.width*9==s.height*16): raise ValueError("clipe precisa ser 9:16 ou 16:9.")
    return s
