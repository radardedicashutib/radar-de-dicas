"""Create a deterministic, hash-verifiable manifest for a final video package."""
import hashlib
import json
from pathlib import Path
from typing import Mapping


def build_render_manifest(final_mp4: bytes, *, job_id: str, product_name: str,
                          scene_ids: list[str], subtitle_srt: str | None = None) -> dict:
    if not isinstance(final_mp4,bytes) or len(final_mp4)<12 or final_mp4[4:8]!=b"ftyp":
        raise ValueError("O pacote precisa conter um MP4 final reconhecível.")
    if not job_id.strip() or not product_name.strip() or not scene_ids:
        raise ValueError("Identificação do trabalho, produto e cenas são obrigatórias.")
    if len(scene_ids)!=len(set(scene_ids)) or any(not item.strip() for item in scene_ids):
        raise ValueError("Identificadores de cena inválidos.")
    assets={"final.mp4":{"size_bytes":len(final_mp4),"sha256":hashlib.sha256(final_mp4).hexdigest()}}
    if subtitle_srt is not None:
        if not subtitle_srt.strip(): raise ValueError("Legenda fornecida está vazia.")
        raw=subtitle_srt.encode("utf-8")
        assets["captions.srt"]={"size_bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    return {"schema_version":1,"job_id":job_id,"product_name":product_name,
            "format":"9:16","scene_ids":list(scene_ids),"assets":assets}


def write_render_manifest(manifest: Mapping, path: str | Path) -> None:
    Path(path).write_text(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+"\\n",encoding="utf-8")
