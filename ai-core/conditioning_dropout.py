"""Deterministic conditioning-drop decision from a supplied random value."""
from __future__ import annotations
def should_drop_condition(random_value:float, probability:float):
 if not 0<=probability<=1 or not 0<=random_value<1: raise ValueError("probabilidade/valor aleatório inválido.")
 return random_value<probability
