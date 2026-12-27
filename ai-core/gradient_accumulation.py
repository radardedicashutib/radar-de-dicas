"""Compute optimizer-step boundaries for gradient accumulation."""
from __future__ import annotations
def accumulation_step(batch_index:int,accumulation_steps:int,total_batches:int):
 if accumulation_steps<1 or total_batches<1 or not 0<=batch_index<total_batches: raise ValueError("índices inválidos.")
 return (batch_index+1)%accumulation_steps==0 or batch_index==total_batches-1
