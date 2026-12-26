import unittest
from unittest.mock import patch
from io import BytesIO
from urllib.error import HTTPError

from safe_download import DownloadRejected, SafeImageDownloader, _PinnedHTTPSConnection


JPEG = bytes.fromhex("ffd8ff") + b"image-data"


class FakeResponse:
    status = 200

    def __init__(self, content=JPEG, content_type="image/jpeg", url="https://cdn.example.com/a.jpg"):
        self.stream = BytesIO(content)
        self.headers = {"Content-Type": content_type, "Content-Length": str(len(content))}
        self.url = url

    def read(self, size=-1):
        return self.stream.read(size)

    def geturl(self):
        return self.url

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.stream.close()


class FakeOpener:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error

    def open(self, request, timeout):
        if self.error:
            raise self.error
        return self.response


def public_resolver(host, port, type):
    return [(None, None, None, None, ("93.184.216.34", port))]


def private_resolver(host, port, type):
    return [(None, None, None, None, ("127.0.0.1", port))]


class SafeImageDownloaderTests(unittest.TestCase):
    def downloader(self, response=None, resolver=public_resolver, max_bytes=1024, error=None):
        return SafeImageDownloader(
            {"example.com"}, resolver=resolver, max_bytes=max_bytes,
            opener=FakeOpener(response or FakeResponse(), error),
        )

    def test_downloads_valid_jpeg(self):
        result = self.downloader().download("https://cdn.example.com/a.jpg")
        self.assertEqual(result.content, JPEG)
        self.assertEqual(result.content_type, "image/jpeg")

    def test_downloads_valid_png(self):
        content = bytes.fromhex("89504e470d0a1a0a") + b"image-data"
        response = FakeResponse(content=content, content_type="image/png")
        result = self.downloader(response=response).download("https://cdn.example.com/a.png")
        self.assertEqual(result.content, content)
        self.assertEqual(result.content_type, "image/png")

    def test_downloads_valid_webp(self):
        content = b"RIFF" + (len(b"WEBPdata") + 4).to_bytes(4, "little") + b"WEBPdata"
        response = FakeResponse(content=content, content_type="image/webp")
        result = self.downloader(response=response).download("https://cdn.example.com/a.webp")
        self.assertEqual(result.content, content)
        self.assertEqual(result.content_type, "image/webp")

    def test_rejects_non_allowlisted_host(self):
        with self.assertRaises(DownloadRejected):
            self.downloader().download("https://evil.test/a.jpg")

    def test_rejects_private_dns(self):
        with self.assertRaises(DownloadRejected):
            self.downloader(resolver=private_resolver).download("https://cdn.example.com/a.jpg")

    def test_rejects_http_and_credentials(self):
        for url in ("http://cdn.example.com/a.jpg", "https://user:pass@cdn.example.com/a.jpg"):
            with self.subTest(url=url), self.assertRaises(DownloadRejected):
                self.downloader().download(url)

    def test_rejects_redirect(self):
        self.downloader(error=HTTPError("https://cdn.example.com/a.jpg", 302, "redirect", {}, None))
        with self.assertRaises(DownloadRejected):
            self.downloader(error=HTTPError("https://cdn.example.com/a.jpg", 302, "redirect", {}, None)).download(
                "https://cdn.example.com/a.jpg"
            )

    def test_rejects_mime_signature_mismatch(self):
        response = FakeResponse(content=b"not-an-image", content_type="image/jpeg")
        with self.assertRaises(DownloadRejected):
            self.downloader(response=response).download("https://cdn.example.com/a.jpg")


    def test_rejects_mixed_public_and_private_dns_answers(self):
        def mixed_resolver(host, port, type):
            return [(None, None, None, None, ('93.184.216.34', port)), (None, None, None, None, ('127.0.0.1', port))]
        with self.assertRaises(DownloadRejected):
            self.downloader(resolver=mixed_resolver).download('https://cdn.example.com/a.jpg')

    def test_https_connection_uses_pinned_ip_and_original_tls_hostname(self):
        class FakeTLSContext:
            verify_mode = 2  # ssl.CERT_REQUIRED
            check_hostname = True
            def __init__(self):
                self.server_hostname = None
            def wrap_socket(self, raw_socket, server_hostname):
                self.server_hostname = server_hostname
                return raw_socket
        raw_socket = object()
        tls_context = FakeTLSContext()
        connection = _PinnedHTTPSConnection('cdn.example.com', pinned_ip='93.184.216.34', timeout=7, context=tls_context)
        with patch('safe_download.socket.create_connection', return_value=raw_socket) as create:
            connection.connect()
        create.assert_called_once_with(('93.184.216.34', 443), 7, source_address=None)
        self.assertIs(connection.sock, raw_socket)
        self.assertEqual(tls_context.server_hostname, 'cdn.example.com')

    def test_rejects_oversized_response(self):
        response = FakeResponse(content=JPEG + b"x" * 2048)
        with self.assertRaises(DownloadRejected):
            self.downloader(response=response, max_bytes=1024).download("https://cdn.example.com/a.jpg")


if __name__ == "__main__":
    unittest.main()
