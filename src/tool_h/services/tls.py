from __future__ import annotations
import ipaddress, socket, ssl
from datetime import datetime, timezone

def inspect_certificate(hostname: str, timeout: float=5.0) -> dict[str,str|int]:
    host=hostname.strip().rstrip(".")
    if not host or len(host)>253 or any(c in host for c in "://@/"): raise ValueError("Enter a hostname only.")
    try: ip=ipaddress.ip_address(host)
    except ValueError: ip=None
    if ip is not None and not ip.is_global: raise ValueError("TLS inspection is limited to public IP addresses.")
    ctx=ssl.create_default_context()
    with socket.create_connection((host,443),timeout=timeout) as raw:
        with ctx.wrap_socket(raw,server_hostname=host if ip is None else None) as conn:
            cert=conn.getpeercert(); expiry=datetime.strptime(cert["notAfter"],"%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
            return {"tls_version":conn.version() or "unknown","cipher":conn.cipher()[0] if conn.cipher() else "unknown","expires_utc":expiry.isoformat(),"days_until_expiry":(expiry-datetime.now(timezone.utc)).days}
