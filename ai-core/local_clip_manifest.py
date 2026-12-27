"""Strict local-only manifest validation for consented training clips."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
def validate_clip_manifest(path,*,require_consent=True):
 p=Path(path).expanduser().resolve()
 data=json.loads(p.read_text(encoding="utf-8"))
 if data.get("schema_version")!=1 or not isinstance(data.get("clips"),list) or not data["clips"]: raise ValueError("manifesto inválido ou vazio.")
 checked=[]
 for row in data["clips"]:
  if not isinstance(row,dict): raise ValueError("registro de clipe inválido.")
  rel=row.get("path"); group=row.get("group_id"); consent=row.get("consent")
  if not isinstance(rel,str) or not rel or Path(rel).is_absolute() or ".." in Path(rel).parts: raise ValueError("caminho local inseguro.")
  clip=(p.parent/rel).resolve()
  if p.parent not in clip.parents or not clip.is_file(): raise ValueError("arquivo de clipe não encontrado dentro da pasta do manifesto.")
  if not isinstance(group,str) or not group.strip(): raise ValueError("group_id obrigatório para evitar vazamento entre divisões.")
  if require_consent and consent is not True: raise ValueError("clipe sem consentimento/licença registrado.")
  digest=hashlib.sha256(clip.read_bytes()).hexdigest()
  if row.get("sha256") and row["sha256"]!=digest: raise ValueError("SHA-256 do clipe não confere.")
  checked.append({"path":str(clip),"group_id":group,"sha256":digest,"consent":consent is True})
 return {"schema_version":1,"clip_count":len(checked),"clips":checked}
