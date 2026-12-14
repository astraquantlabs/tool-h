import socket

import pytest

from tool_h.services.tls import inspect_certificate


def test_tls_rejects_private_dns_resolution(monkeypatch: pytest.MonkeyPatch) -> None:
    def private_resolution(*args: object, **kwargs: object) -> list[tuple]:
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.10", 443))]

    monkeypatch.setattr(socket, "getaddrinfo", private_resolution)
    with pytest.raises(ValueError, match="public destinations"):
        inspect_certificate("internal.example")
