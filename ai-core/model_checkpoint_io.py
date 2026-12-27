"""Safe local state-dict checkpoint IO; no downloads and no executable pickle loading."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
def sha256_file(path):
 digest=hashlib.sha256()
 with Path(path).open("rb") as f:
  for chunk in iter(lambda:f.read(1024*1024),b""): digest.update(chunk)
 return digest.hexdigest()
def write_checkpoint_manifest(checkpoint_path,manifest_path,*,model_id,model_version,architecture):
 path=Path(checkpoint_path).resolve()
 if not path.is_file(): raise ValueError("Checkpoint local não encontrado.")
 if not all(isinstance(v,str) and v.strip() for v in (model_id,model_version,architecture)):
  raise ValueError("Identificação do modelo incompleta.")
 payload={"schema_version":1,"model_id":model_id,"model_version":model_version,"architecture":architecture,"checkpoint_file":path.name,"sha256":sha256_file(path)}
 Path(manifest_path).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 return payload
def verify_checkpoint(checkpoint_path,manifest_path):
 try:
  manifest=json.loads(Path(manifest_path).read_text(encoding="utf-8"))
  path=Path(checkpoint_path).resolve()
  if not path.is_file() or not isinstance(manifest,dict) or manifest.get("checkpoint_file")!=path.name: return False
  expected=manifest.get("sha256",manifest.get("checkpoint_sha256"))
  return isinstance(expected,str) and sha256_file(path)==expected
 except (OSError,ValueError,TypeError,json.JSONDecodeError):
  return False
