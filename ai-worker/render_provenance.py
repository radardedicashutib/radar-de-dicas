"""Record reproducible local render inputs without storing secrets."""
import hashlib
import json

def build_render_provenance(*, engine_version: str, model_id: str,
                            model_revision: str, prompt: str,
                            product_sha256: str, seed: int) -> dict:
    if not all(isinstance(v, str) and v.strip() for v in
               (engine_version, model_id, model_revision, prompt)):
        raise ValueError("Identificação do motor, modelo e prompt são obrigatórias.")
    if len(product_sha256) != 64 or any(c not in "0123456789abcdef" for c in product_sha256.lower()):
        raise ValueError("Hash da referência do produto inválido.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("Seed inválida.")
    safe = {"engine_version":engine_version,"model_id":model_id,
            "model_revision":model_revision,"prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest(),
            "product_sha256":product_sha256.lower(),"seed":seed}
    safe["provenance_sha256"] = hashlib.sha256(
        json.dumps(safe, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return safe
