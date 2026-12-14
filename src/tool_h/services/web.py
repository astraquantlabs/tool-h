from __future__ import annotations

import http.client
import ipaddress
import socket
import ssl
import urllib.parse
from typing import Any

HEADERS = {
    "strict-transport-security": "Enforces HTTPS in browsers.",
    "content-security-policy": "Restricts resource loading.",
    "x-content-type-options": "Reduces MIME sniffing.",
    "referrer-policy": "Controls referrer disclosure.",
    "permissions-policy": "Restricts browser features.",
}


class _PinnedHTTPConnection(http.client.HTTPConnection):
    def __init__(self, host: str, port: int, address: str, timeout: float) -> None:
        super().__init__(host, port, timeout=timeout)
        self._pinned_address = address

    def connect(self) -> None:
        self.sock = socket.create_connection(
            (self._pinned_address, self.port), self.timeout, self.source_address
        )


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, host: str, port: int, address: str, timeout: float) -> None:
        super().__init__(host, port, timeout=timeout, context=ssl.create_default_context())
        self._pinned_address = address

    def connect(self) -> None:
        raw_socket = socket.create_connection(
            (self._pinned_address, self.port), self.timeout, self.source_address
        )
        self.sock = self._context.wrap_socket(raw_socket, server_hostname=self.host)


def _validated_target(value: str) -> tuple[str, str, int, str, str]:
    raw = value.strip()
    if len(raw) > 2048 or any(ord(char) < 32 for char in raw):
        raise ValueError("URL is invalid or exceeds 2048 characters.")
    parsed = urllib.parse.urlsplit(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Provide a complete HTTP or HTTPS URL.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not accepted.")
    try:
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
    except ValueError as exc:
        raise ValueError("URL port is invalid.") from exc
    if port not in {80, 443}:
        raise ValueError("Only standard web ports 80 and 443 are accepted.")

    host = parsed.hostname
    try:
        literal = ipaddress.ip_address(host)
        addresses = [literal]
    except ValueError:
        try:
            records = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            addresses = sorted(
                {ipaddress.ip_address(record[4][0]) for record in records},
                key=lambda address: (address.version, int(address)),
            )
        except (OSError, ValueError) as exc:
            raise ValueError("Hostname could not be resolved.") from exc

    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("Only publicly routable destinations are accepted.")
    pinned_address = str(addresses[0])
    path = urllib.parse.urlunsplit(("", "", parsed.path or "/", parsed.query, ""))
    safe_url = urllib.parse.urlunsplit(
        (parsed.scheme, parsed.netloc, parsed.path or "/", parsed.query, "")
    )
    return safe_url, host, port, pinned_address, path


def validate_public_url(value: str) -> str:
    safe_url, _, _, _, _ = _validated_target(value)
    return safe_url


def _request_pinned(
    host: str, port: int, address: str, scheme: str, path: str, timeout: float
) -> tuple[int, dict[str, str]]:
    connection: http.client.HTTPConnection
    if scheme == "https":
        connection = _PinnedHTTPSConnection(host, port, address, timeout)
    else:
        connection = _PinnedHTTPConnection(host, port, address, timeout)
    try:
        host_header = f"[{host}]" if ":" in host else host
        connection.request(
            "HEAD",
            path,
            headers={
                "Host": host_header,
                "User-Agent": "TOOL-H-Defensive-Audit/2.1",
                "Connection": "close",
            },
        )
        response = connection.getresponse()
        return response.status, {key.lower(): value for key, value in response.getheaders()}
    finally:
        connection.close()


def inspect_headers(url: str, timeout: float = 5.0) -> dict[str, Any]:
    if not 1 <= timeout <= 15:
        raise ValueError("Timeout must be between 1 and 15 seconds.")
    safe_url, host, port, address, path = _validated_target(url)
    scheme = urllib.parse.urlsplit(safe_url).scheme
    status, response_headers = _request_pinned(host, port, address, scheme, path, timeout)
    return {
        "status": status,
        "url": safe_url,
        "connected_ip": address,
        "headers": {
            key: {"present": key in response_headers, "description": description}
            for key, description in HEADERS.items()
        },
    }
