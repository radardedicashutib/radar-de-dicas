"""Safe HTTPS image downloader for product references.

Callers must supply an explicit hostname allowlist based on verified image CDN
hosts used by the project. Redirects are disabled to avoid redirect-based SSRF.
"""
from __future__ import annotations

import ipaddress
import socket
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from http.client import HTTPSConnection
from urllib.request import HTTPSHandler, HTTPRedirectHandler, ProxyHandler, Request, build_opener
from urllib.parse import urlparse


MAX_IMAGE_BYTES = 12 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


class DownloadRejected(ValueError):
    pass


@dataclass(frozen=True)
class DownloadedImage:
    content: bytes
    content_type: str
    source_host: str


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _host_allowed(host: str, allowlist: frozenset[str]) -> bool:
    normalized = host.rstrip(".").lower()
    return any(
        normalized == item or normalized.endswith("." + item)
        for item in allowlist
    )


def _validate_public_dns(host: str, resolver=socket.getaddrinfo) -> str:
    """Return one validated public IP to pin to the actual HTTPS connection."""
    try:
        records = resolver(host, 443, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise DownloadRejected("Não foi possível validar o endereço da imagem.") from exc
    if not records:
        raise DownloadRejected("O domínio da imagem não possui endereço válido.")
    public_ips = []
    for record in records:
        try:
            raw_ip = record[4][0].split("%", 1)[0]
            address = ipaddress.ip_address(raw_ip)
        except (ValueError, IndexError, TypeError) as exc:
            raise DownloadRejected("O domínio retornou um IP inválido.") from exc
        # Reject the whole hostname if any answer is non-public.
        if not address.is_global:
            raise DownloadRejected("O domínio resolve para um endereço não público.")
        if raw_ip not in public_ips:
            public_ips.append(raw_ip)
    return public_ips[0]


class _PinnedHTTPSConnection(HTTPSConnection):
    """HTTPS connection pinned to a previously validated IP, with TLS SNI intact."""

    def __init__(self, host, *, pinned_ip, **kwargs):
        super().__init__(host, **kwargs)
        self._pinned_ip = pinned_ip

    def connect(self):
        sock = socket.create_connection(
            (self._pinned_ip, self.port),
            self.timeout,
            source_address=self.source_address,
        )
        if self._tunnel_host:
            self.sock = sock
            self._tunnel()
        self.sock = self._context.wrap_socket(
            sock, server_hostname=self.host
        )


class _PinnedHTTPSHandler(HTTPSHandler):
    def __init__(self, pinned_ip):
        super().__init__()
        self._pinned_ip = pinned_ip

    def https_open(self, request):
        return self.do_open(
            lambda host, **kwargs: _PinnedHTTPSConnection(
                host, pinned_ip=self._pinned_ip, **kwargs
            ),
            request,
        )


class SafeImageDownloader:
    def __init__(
        self,
        allowed_hosts,
        *,
        max_bytes: int = MAX_IMAGE_BYTES,
        timeout: int = 15,
        resolver=socket.getaddrinfo,
        opener=None,
    ):
        hosts = frozenset(str(host).strip().lower().rstrip(".") for host in allowed_hosts)
        if not hosts or any(not host or "/" in host or ":" in host for host in hosts):
            raise ValueError("Configure uma allowlist explícita de domínios de imagem.")
        if not 1024 <= max_bytes <= MAX_IMAGE_BYTES:
            raise ValueError("Limite de download inválido.")
        if not 1 <= timeout <= 60:
            raise ValueError("Timeout de download inválido.")
        self.allowed_hosts = hosts
        self.max_bytes = max_bytes
        self.timeout = timeout
        self.resolver = resolver
        # Custom openers are retained for deterministic tests/injection. The
        # production opener is built per request after DNS validation.
        self.opener = opener

    def download(self, url: str) -> DownloadedImage:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower().rstrip(".")
        if (
            parsed.scheme != "https"
            or not host
            or parsed.username
            or parsed.password
            or parsed.port not in (None, 443)
            or parsed.fragment
        ):
            raise DownloadRejected("A URL da imagem não é permitida.")
        if not _host_allowed(host, self.allowed_hosts):
            raise DownloadRejected("O domínio da imagem não está na allowlist.")
        pinned_ip = _validate_public_dns(host, self.resolver)

        request = Request(
            url,
            headers={"User-Agent": "RoboCriadorVideos/1.0", "Accept": "image/jpeg,image/png,image/webp"},
            method="GET",
        )
        try:
            opener = self.opener or build_opener(
                ProxyHandler({}), _PinnedHTTPSHandler(pinned_ip), _NoRedirect()
            )
            response = opener.open(request, timeout=self.timeout)
        except HTTPError as exc:
            if exc.code in {301, 302, 303, 307, 308}:
                raise DownloadRejected("Redirecionamentos de imagem não são permitidos.") from None
            raise DownloadRejected(f"Servidor da imagem retornou HTTP {exc.code}.") from None
        except (URLError, TimeoutError, OSError) as exc:
            raise DownloadRejected(f"Falha ao baixar imagem ({type(exc).__name__}).") from None

        with response:
            status = getattr(response, "status", 200)
            if status != 200:
                raise DownloadRejected("Resposta HTTP da imagem inválida.")
            final_url = response.geturl()
            final = urlparse(final_url)
            if final.scheme != "https" or (final.hostname or "").lower().rstrip(".") != host:
                raise DownloadRejected("O endereço final da imagem não corresponde à origem.")
            content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if content_type not in ALLOWED_IMAGE_TYPES:
                raise DownloadRejected("Formato de imagem não permitido.")
            declared = response.headers.get("Content-Length")
            if declared:
                try:
                    if int(declared) > self.max_bytes:
                        raise DownloadRejected("A imagem excede o limite permitido.")
                except ValueError:
                    raise DownloadRejected("Tamanho declarado da imagem inválido.") from None
            chunks = []
            total = 0
            while True:
                chunk = response.read(min(65536, self.max_bytes + 1 - total))
                if not chunk:
                    break
                total += len(chunk)
                if total > self.max_bytes:
                    raise DownloadRejected("A imagem excede o limite permitido.")
                chunks.append(chunk)

        content = b"".join(chunks)
        if not content:
            raise DownloadRejected("O servidor retornou uma imagem vazia.")
        signatures = {
            "image/jpeg": lambda b: b.startswith(b"\\xff\\xd8\\xff"),
            "image/png": lambda b: b.startswith(b"\\x89PNG\\r\\n\\x1a\\n"),
            "image/webp": lambda b: len(b) >= 12 and b[:4] == b"RIFF" and b[8:12] == b"WEBP",
        }
        if not signatures[content_type](content):
            raise DownloadRejected("O conteúdo não corresponde ao formato declarado.")
        return DownloadedImage(content, content_type, host)
