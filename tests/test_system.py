from tool_h.services import system


def test_system_snapshot_works_without_psutil(monkeypatch):
    monkeypatch.setattr(system, "psutil", None)

    result = system.system_snapshot()

    assert result["platform"]
    assert result["python"]
    assert result["cpu_logical"] >= 1
    assert result["memory_total_bytes"] >= 0
    assert result["disk_total_bytes"] >= 0


def test_network_interfaces_lists_names_without_psutil(monkeypatch):
    monkeypatch.setattr(system, "psutil", None)
    monkeypatch.setattr(system.socket, "if_nameindex", lambda: [(1, "lo"), (2, "wlan0")])

    result = system.network_interfaces()

    assert [row["interface"] for row in result] == ["lo", "wlan0"]
    assert all(row["address"] == "" for row in result)
