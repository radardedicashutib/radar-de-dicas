"""Supabase Storage adapter for private generated MP4 files.

Uses only the Python standard library. The service-role key must be injected
through the process environment by the private backend; never expose it to the
browser or commit it to the repository.
"""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urljoin, urlparse
from urllib.request import Request, urlopen

from result_storage import StoredObject


class SupabaseStorageError(RuntimeError):
    pass


class SupabasePrivateVideoStorage:
    def __init__(self, project_url: str, service_role_key: str, timeout: int = 30):
        parsed = urlparse(project_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("A URL do Supabase deve usar HTTPS.")
        if not service_role_key or not service_role_key.strip():
            raise ValueError("A credencial privada do Supabase não foi configurada.")
        if not 1 <= timeout <= 120:
            raise ValueError("Timeout de armazenamento inválido.")
        self.base_url = project_url.rstrip("/") + "/storage/v1"
        self._key = service_role_key
        self.timeout = timeout

    def _request(self, method: str, path: str, *, body: bytes | None = None,
                 content_type: str | None = None, extra_headers: dict | None = None):
        url = self.base_url + path
        headers = {
            "apikey": self._key,
            "Authorization": f"Bearer {self._key}",
        }
        if content_type:
            headers["Content-Type"] = content_type
        if extra_headers:
            headers.update(extra_headers)
        request = Request(url, data=body, headers=headers, method=method)
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return response.status, dict(response.headers.items()), response.read()
        except HTTPError as exc:
            # Do not include request headers or credentials in surfaced errors.
            detail = exc.read(1024).decode("utf-8", errors="replace")
            raise SupabaseStorageError(
                f"Supabase Storage retornou HTTP {exc.code}: {detail[:300]}"
            ) from None
        except (URLError, TimeoutError, OSError) as exc:
            raise SupabaseStorageError(
                f"Falha de comunicação com Supabase Storage ({type(exc).__name__})."
            ) from None

    @staticmethod
    def _object_path(bucket: str, key: str) -> str:
        if not bucket or "/" in bucket or not key or key.startswith("/"):
            raise ValueError("Bucket ou caminho de objeto inválido.")
        encoded_bucket = quote(bucket, safe="")
        encoded_key = "/".join(quote(part, safe="") for part in key.split("/"))
        if any(part in {"", ".", ".."} for part in key.split("/")):
            raise ValueError("Caminho de objeto inválido.")
        return f"/object/{encoded_bucket}/{encoded_key}"

    def upload(self, bucket: str, key: str, content: bytes, content_type: str) -> None:
        if not isinstance(content, bytes) or not content:
            raise ValueError("O conteúdo do MP4 está vazio.")
        if content_type != "video/mp4":
            raise ValueError("Somente video/mp4 pode ser enviado.")
        path = self._object_path(bucket, key)
        self._request(
            "POST",
            path,
            body=content,
            content_type="video/mp4",
            extra_headers={"x-upsert": "true"},
        )

    def head(self, bucket: str, key: str) -> StoredObject | None:
        path = self._object_path(bucket, key)
        try:
            _, headers, _ = self._request("HEAD", path)
        except SupabaseStorageError as exc:
            if "HTTP 404" in str(exc):
                return None
            raise
        normalized = {name.lower(): value for name, value in headers.items()}
        raw_size = normalized.get("content-length")
        raw_type = normalized.get("content-type", "")
        try:
            size = int(raw_size) if raw_size is not None else -1
        except ValueError:
            size = -1
        return StoredObject(key=key, content_type=raw_type, size_bytes=size)

    def create_signed_url(self, bucket: str, key: str, expires_in: int) -> str:
        if not 1 <= expires_in <= 3600:
            raise ValueError("A validade do link deve ficar entre 1 e 3600 segundos.")
        path = self._object_path(bucket, key)
        body = json.dumps({"expiresIn": expires_in}).encode("utf-8")
        _, _, raw = self._request(
            "POST",
            path.replace("/object/", "/object/sign/", 1),
            body=body,
            content_type="application/json",
        )
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise SupabaseStorageError("Resposta inválida ao criar link assinado.") from None
        signed = data.get("signedURL") or data.get("signedUrl")
        if not isinstance(signed, str) or not signed:
            raise SupabaseStorageError("Supabase não retornou o link assinado.")
        if signed.startswith("https://"):
            result = signed
        elif signed.startswith("/"):
            origin = urlparse(self.base_url)
            result = f"{origin.scheme}://{origin.netloc}{signed}"
        else:
            result = urljoin(self.base_url + "/", signed)
        parsed = urlparse(result)
        if parsed.scheme != "https" or parsed.netloc != urlparse(self.base_url).netloc:
            raise SupabaseStorageError("O link assinado retornado não pertence ao projeto Supabase.")
        return result
