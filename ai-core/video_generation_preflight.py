"""Hard preflight gate before attempting expensive local video generation."""
from __future__ import annotations
def generation_preflight(*,checkpoint_path,manifest_path,torch_available,cuda_available,clip_decoder_available,output_directory):
 from pathlib import Path
 from model_checkpoint_io import verify_checkpoint
 cp=Path(checkpoint_path).expanduser(); mp=Path(manifest_path).expanduser()
 errors=[]
 if not torch_available: errors.append("pytorch-missing")
 if not cp.is_file() or not mp.is_file() or not verify_checkpoint(cp,mp): errors.append("checkpoint-missing-or-invalid")
 if not clip_decoder_available: errors.append("clip-decoder-missing")
 out=Path(output_directory).expanduser()
 if not out.exists() or not out.is_dir(): errors.append("output-directory-missing")
 return {"ready":not errors,"errors":errors,"device":"cuda" if cuda_available else "cpu","requires_local_training":not cp.is_file()}
