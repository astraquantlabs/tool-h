from __future__ import annotations

import ipaddress
import socket
import ssl
from datetime import datetime, timezone


def inspect_certificate(hostname: str, timeout: float = 5.0) -> dict[str, str | int]:
    host = hostname.strip().rstrip(".")
    if not host or len(host) > 253 or any(char in host for char in "://@/"):
        raise ValueError("Enter a hostname only.")

    try:
        addresses = sorted({
            ipaddress.ip_address(item[4][0])
            for item in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        }, key=lambda address: (address.version, int(address)))
    except (OSError, ValueError) as exc:
        raise ValueError("Hostname resolution failed.") from exc

    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("TLS inspection is limited to public destinations.")

    context = ssl.create_default_context()
    last_error: OSError | None = None
    for address in addresses:
        try:
            with socket.create_connection((str(address), 443), timeout=timeout) as raw:
                with context.wrap_socket(raw, server_hostname=host) as connection:
                    certificate = connection.getpeercert()
                    expiry = datetime.strptime(
                        certificate["notAfter"], "%b %d %H:%M:%S %Y %Z"
                    ).replace(tzinfo=timezone.utc)
                    return {
                        "tls_version": connection.version() or "unknown",
                        "cipher": connection.cipher()[0] if connection.cipher() else "unknown",
                        "expires_utc": expiry.isoformat(),
                        "days_until_expiry": (expiry - datetime.now(timezone.utc)).days,
                    }
        except OSError as exc:
            last_error = exc
    raise ValueError(f"TLS connection failed: {last_error}")
