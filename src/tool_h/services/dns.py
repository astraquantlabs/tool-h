from __future__ import annotations
import ipaddress
import socket

def resolve_hostname(hostname: str) -> list[str]:
    host=hostname.strip().rstrip(".")
    if not host or len(host)>253 or any(c.isspace() for c in host) or any(c in host for c in "://@/"):
        raise ValueError("Enter a hostname only, not a URL or path.")
    try: records=socket.getaddrinfo(host,None,type=socket.SOCK_STREAM)
    except socket.gaierror as exc: raise ValueError(f"DNS lookup failed: {exc}") from exc
    return sorted({r[4][0] for r in records})

def classify_address(value: str) -> str:
    address=ipaddress.ip_address(value)
    if address.is_loopback: return "loopback"
    if address.is_private: return "private"
    if address.is_link_local: return "link-local"
    return "public" if address.is_global else "non-public"
