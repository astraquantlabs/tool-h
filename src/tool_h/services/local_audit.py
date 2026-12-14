from __future__ import annotations

import socket
from typing import Any

try:
    import psutil
except ImportError:  # Android/Termux: listener metadata is unavailable without psutil.
    psutil = None  # type: ignore[assignment]


def list_listening_services() -> dict[str, Any]:
    """Inventory sockets already listening on this device; never probes remote hosts."""
    if psutil is None:
        return {
            "available": False,
            "warning": "Listener inventory requires psutil, which is unavailable on Android/Termux.",
            "listeners": [],
        }

    try:
        connections = psutil.net_connections(kind="inet")
    except (psutil.AccessDenied, OSError, NotImplementedError) as exc:
        return {"available": False, "warning": f"Listener inventory unavailable: {exc}", "listeners": []}

    listeners: list[dict[str, Any]] = []
    for connection in connections:
        if connection.status != psutil.CONN_LISTEN or not connection.laddr:
            continue
        address = connection.laddr.ip if hasattr(connection.laddr, "ip") else connection.laddr[0]
        port = connection.laddr.port if hasattr(connection.laddr, "port") else connection.laddr[1]
        process_name = "unavailable"
        if connection.pid is not None:
            try:
                process_name = psutil.Process(connection.pid).name()
            except (psutil.AccessDenied, psutil.NoSuchProcess, psutil.ZombieProcess):
                pass
        listeners.append({
            "address": str(address),
            "port": int(port),
            "pid": connection.pid,
            "process": process_name,
            "family": "IPv6" if connection.family == socket.AF_INET6 else "IPv4",
        })

    listeners.sort(key=lambda item: (item["address"], item["port"], item["pid"] or 0))
    return {"available": True, "warning": None, "listeners": listeners}
