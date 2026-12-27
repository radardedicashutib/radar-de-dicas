"""Input contract for a future learned product-reference encoder."""
from __future__ import annotations
from dataclasses import dataclass
@dataclass(frozen=True)
class ImageCondition:
    width:int
    height:int
    channels:int=3
    pixel_range:str="0_1"
    sha256:str=""
def validate_image_condition(x):
    import re
    if not isinstance(x,ImageCondition): raise TypeError("referência inválida.")
    if x.width<8 or x.height<8 or x.channels!=3 or x.pixel_range!="0_1": raise ValueError("imagem deve ser RGB, >=8px e normalizada em [0,1].")
    if not re.fullmatch(r"[0-9a-f]{64}",x.sha256): raise ValueError("SHA-256 inválido.")
    return x
