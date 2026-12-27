"""Export decoded RGB clip frames as numbered PNG files using Pillow locally."""
from __future__ import annotations
from pathlib import Path
def export_clip_frames(frames,output_directory):
 if getattr(frames,"ndim",None)!=5 or not hasattr(frames,"shape") or frames.shape[0]!=1 or frames.shape[1]!=3: raise ValueError("esperado [1,3,T,H,W].")
 try: from PIL import Image
 except ImportError as exc: raise RuntimeError("Pillow local é necessário para exportar quadros.") from exc
 root=Path(output_directory).expanduser().resolve(); root.mkdir(parents=True,exist_ok=True)
 written=[]
 for i in range(frames.shape[2]):
  frame=frames[0,:,:, :,i] if False else frames[0,:,i].detach().cpu().clamp(0,1)
  array=(frame.permute(1,2,0).numpy()*255).round().astype("uint8")
  path=root/f"frame-{i:05d}.png"; Image.fromarray(array,"RGB").save(path); written.append(str(path))
 return written
