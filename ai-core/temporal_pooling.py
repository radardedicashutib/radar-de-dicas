"""Pool frame feature vectors into fixed-size temporal windows."""
from __future__ import annotations
def temporal_mean_pool(frames,window:int):
 if window<1 or not frames or window>len(frames): raise ValueError("janela inválida.")
 width=len(frames[0])
 if width<1 or any(len(f)!=width for f in frames): raise ValueError("dimensões inconsistentes.")
 out=[]
 for start in range(0,len(frames)-window+1,window):
  chunk=frames[start:start+window]
  out.append([sum(float(row[j]) for row in chunk)/window for j in range(width)])
 return out
