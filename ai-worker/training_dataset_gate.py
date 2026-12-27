"""Fail-closed readiness gate for a local training dataset manifest."""
from pathlib import Path
import json

def validate_training_dataset_manifest(path: str | Path, *, min_samples: int = 100) -> dict:
    manifest_path=Path(path)
    if not manifest_path.is_file():
        raise ValueError("Manifesto do dataset não encontrado.")
    try:
        data=json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError,UnicodeDecodeError,json.JSONDecodeError):
        raise ValueError("Manifesto do dataset inválido ou ilegível.") from None
    samples=data.get("samples") if isinstance(data,dict) else None
    if not isinstance(samples,list) or len(samples)<min_samples:
        raise ValueError("Dataset ainda não possui a quantidade mínima de amostras.")
    ids=set()
    for item in samples:
        if not isinstance(item,dict):
            raise ValueError("Registro de dataset inválido.")
        sample_id=item.get("id")
        if not isinstance(sample_id,str) or not sample_id.strip() or sample_id in ids:
            raise ValueError("Identificador de amostra ausente ou duplicado.")
        ids.add(sample_id)
        if item.get("consent") is not True or not item.get("license"):
            raise ValueError("Amostra sem consentimento ou licença comprovados.")
        if item.get("split") not in {"train","validation","test"}:
            raise ValueError("Amostra sem divisão válida.")
    return {"ready":True,"sample_count":len(samples),
            "split_counts":{name:sum(1 for x in samples if x["split"]==name)
                            for name in ("train","validation","test")}}
