"""Validate product-reference image bytes before model conditioning."""
import hashlib

def validate_product_reference(content: bytes, *, max_bytes: int=20*1024*1024) -> dict:
    if not isinstance(content,bytes) or not content or len(content)>max_bytes:
        raise ValueError("Imagem de referência vazia ou acima do limite.")
    signatures=((b"\xff\xd8\xff","jpeg"),(b"\x89PNG\r\n\x1a\n","png"),
                (b"RIFF","webp"))
    kind=None
    for magic,name in signatures:
        if content.startswith(magic):
            kind=name; break
    if kind=="webp" and content[8:12]!=b"WEBP":
        raise ValueError("Cabeçalho WebP inválido.")
    if kind is None:
        raise ValueError("A referência precisa ser JPEG, PNG ou WebP.")
    return {"format":kind,"size_bytes":len(content),
            "sha256":hashlib.sha256(content).hexdigest(),"valid":True}
