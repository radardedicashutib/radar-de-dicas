"""Sinusoidal positional encodings for token sequences (pure Python)."""
from __future__ import annotations
import math
def positional_encoding(length:int,dimensions:int):
 if length<1 or dimensions<2: raise ValueError("dimensões inválidas.")
 rows=[]
 for pos in range(length):
  row=[]
  for i in range(dimensions):
   angle=pos/(10000**(2*(i//2)/dimensions))
   row.append(math.sin(angle) if i%2==0 else math.cos(angle))
  rows.append(row)
 return rows
