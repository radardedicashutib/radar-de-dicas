"""Check local runtime prerequisites before attempting MP4 generation."""
from __future__ import annotations
import importlib.util,shutil
def runtime_preflight():
 missing=[]
 if importlib.util.find_spec("torch") is None: missing.append("pytorch")
 if importlib.util.find_spec("PIL") is None: missing.append("pillow")
 if shutil.which("ffmpeg") is None: missing.append("ffmpeg")
 return {"ready":not missing,"missing":missing,"execution":"local-only","trained_checkpoint_required":True}
