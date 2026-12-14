import socket
from types import SimpleNamespace

from tool_h.services import local_audit


def test_listener_inventory_is_gracefully_unavailable_without_psutil(monkeypatch):
    monkeypatch.setattr(local_audit, "psutil", None)

    result = local_audit.list_listening_services()

    assert result["available"] is False
    assert result["listeners"] == []
    assert "psutil" in result["warning"]


def test_listener_inventory_only_returns_local_listeners(monkeypatch):
    fake = SimpleNamespace(
        CONN_LISTEN="LISTEN",
        CONN_ESTABLISHED="ESTABLISHED",
        AccessDenied=type("AccessDenied", (Exception,), {}),
        NoSuchProcess=type("NoSuchProcess", (Exception,), {}),
        ZombieProcess=type("ZombieProcess", (Exception,), {}),
        net_connections=lambda kind: [
            SimpleNamespace(
                status="LISTEN",
                laddr=SimpleNamespace(ip="127.0.0.1", port=8080),
                pid=42,
                family=socket.AF_INET,
            ),
            SimpleNamespace(
                status="ESTABLISHED",
                laddr=SimpleNamespace(ip="10.0.0.2", port=50000),
                pid=43,
                family=socket.AF_INET,
            ),
        ],
        Process=lambda pid: SimpleNamespace(name=lambda: "dev-server"),
    )
    monkeypatch.setattr(local_audit, "psutil", fake)

    result = local_audit.list_listening_services()

    assert result["available"] is True
    assert len(result["listeners"]) == 1
    assert result["listeners"][0]["address"] == "127.0.0.1"
    assert result["listeners"][0]["port"] == 8080
    assert result["listeners"][0]["process"] == "dev-server"
