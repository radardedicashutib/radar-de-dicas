"""Verify local model checkpoint files against an explicit manifest."""
import hashlib
from pathlib import Path

def verify_checkpoint(root: str | Path, files: dict[str,str]) -> dict:
    base=Path(root).resolve()
    if not base.is_dir() or not files:
        raise ValueError("Diretório e manifesto do checkpoint são obrigatórios.")
    verified={}
    for relative, expected in sorted(files.items()):
        path=(base/relative).resolve()
        if base not in path.parents or not path.is_file():
            raise ValueError("Arquivo do checkpoint ausente ou fora da pasta autorizada.")
        if len(expected)!=64 or any(c not in "0123456789abcdef" for c in expected.lower()):
            raise ValueError("Hash SHA-256 inválido no manifesto.")
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=expected.lower():
            raise ValueError("Integridade do checkpoint não confere.")
        verified[relative]={"size_bytes":path.stat().st_size,"sha256":digest}
    return {"verified":True,"file_count":len(verified),"files":verified}
