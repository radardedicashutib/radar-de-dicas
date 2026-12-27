"""Load only a locally verified state-dict checkpoint; never download weights."""
from __future__ import annotations
from pathlib import Path
from model_checkpoint_io import verify_checkpoint
class CheckpointRejected(RuntimeError): pass
def load_verified_state_dict(model,checkpoint_path,manifest_path,*,device="cpu"):
 cp=Path(checkpoint_path).expanduser().resolve(); mp=Path(manifest_path).expanduser().resolve()
 if not verify_checkpoint(cp,mp): raise CheckpointRejected("Checkpoint ausente ou SHA-256 divergente.")
 try:
  import torch
 except ImportError as exc: raise CheckpointRejected("PyTorch local não está instalado.") from exc
 try: state=torch.load(cp,map_location=device,weights_only=True)
 except TypeError: raise CheckpointRejected("Esta versão do PyTorch não oferece carregamento seguro weights_only.")
 if not isinstance(state,dict) or not all(isinstance(k,str) for k in state): raise CheckpointRejected("Formato state_dict inválido.")
 model.load_state_dict(state,strict=True); return model
