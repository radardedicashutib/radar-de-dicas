"""Create deterministic batch slices without shuffling source data."""
from __future__ import annotations
def make_batch_plan(sample_count:int,batch_size:int,drop_last:bool=False):
 if sample_count<1 or batch_size<1: raise ValueError("quantidades precisam ser positivas.")
 batches=[list(range(i,min(i+batch_size,sample_count))) for i in range(0,sample_count,batch_size)]
 if drop_last and batches and len(batches[-1])<batch_size: batches.pop()
 return batches
