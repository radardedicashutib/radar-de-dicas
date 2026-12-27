"""Track validation metrics and select best epoch without hidden state."""
from __future__ import annotations
def select_best_epoch(records,metric_key:str="loss"):
 if not records or not metric_key: raise ValueError("registros vazios ou chave inválida.")
 import math
 best=None
 for row in records:
  if metric_key not in row: raise ValueError("métrica ausente.")
  value=float(row[metric_key])
  if not math.isfinite(value): raise ValueError("métrica não finita.")
  if best is None or value<best["value"]: best={"epoch":row.get("epoch"),"value":value}
 return best
