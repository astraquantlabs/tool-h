import socket
from types import SimpleNamespace

import psutil

from tool_h.services.local_audit import list_listening_services


def test_listener_inventory_only_returns_local_listeners(monkeypatch):
    listener = SimpleNamespace(
        status=psutil.CONN_LISTEN,
        laddr=SimpleNamespace(ip="127.0.0.1", port=8080),
        pid=42,
        family=socket.AF_INET,
    )
    established = SimpleNamespace(
        status=psutil.CONN_ESTABLISHED,
        laddr=SimpleNamespace(ip="10.0.0.2", port=50000),
        pid=43,
        family=socket.AF_INET,
    )
    monkeypatch.setattr(psutil, "net_connections", lambda kind: [listener, established])
    monkeypatch.setattr(psutil, "Process", lambda pid: SimpleNamespace(name=lambda: "dev-server"))

    result = list_listening_services()

    assert result["available"] is True
    assert len(result["listeners"]) == 1
    assert result["listeners"][0]["address"] == "127.0.0.1"
    assert result["listeners"][0]["port"] == 8080
    assert result["listeners"][0]["process"] == "dev-server"


def test_listener_inventory_handles_permission_denied(monkeypatch):
    monkeypatch.setattr(
        psutil,
        "net_connections",
        lambda kind: (_ for _ in ()).throw(psutil.AccessDenied()),
    )
    result = list_listening_services()
    assert result["available"] is False
    assert result["listeners"] == []
