import socket

import pytest

from tool_h.services import web


def test_web_check_rejects_private_destination(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443))
    ])
    with pytest.raises(ValueError, match="public"):
        web.inspect_headers("https://example.test")


def test_web_check_rejects_mixed_public_and_private_addresses(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443)),
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.8", 443)),
    ])
    with pytest.raises(ValueError, match="public"):
        web.inspect_headers("https://example.test")


def test_web_check_connects_to_validated_ip(monkeypatch):
    observed = {}
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))
    ])
    def fake_request(host, port, address, scheme, path, timeout):
        observed.update(host=host, port=port, address=address, scheme=scheme, path=path)
        return 200, {"content-security-policy": "default-src 'self'"}
    monkeypatch.setattr(web, "_request_pinned", fake_request)
    result = web.inspect_headers("https://example.test/security")
    assert observed["address"] == "93.184.216.34"
    assert result["status"] == 200
    assert result["headers"]["content-security-policy"]["present"] is True


def test_web_check_rejects_unexpected_port():
    with pytest.raises(ValueError, match="ports 80 and 443"):
        web.validate_public_url("https://example.test:8443")
