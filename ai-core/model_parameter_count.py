"""Count trainable and frozen parameters from explicit shape metadata."""
from __future__ import annotations
def count_parameters(parameter_shapes):
 trainable=frozen=0
 for item in parameter_shapes:
  shape=item.get("shape"); n=item.get("trainable",True)
  if not isinstance(shape,(list,tuple)) or any(isinstance(x,bool) or not isinstance(x,int) or x<1 for x in shape): raise ValueError("shape inválido.")
  count=1
  for dim in shape: count*=dim
  if n: trainable+=count
  else: frozen+=count
 return {"trainable":trainable,"frozen":frozen,"total":trainable+frozen}
