from __future__ import annotations

import os
import platform
import shutil
import socket
from typing import Any

try:
    import psutil
except ImportError:  # Android/Termux: psutil does not support this platform.
    psutil = None  # type: ignore[assignment]


def _memory_stats() -> tuple[int, int]:
    """Return total and available memory in bytes using portable fallbacks."""
    if psutil is not None:
        memory = psutil.virtual_memory()
        return int(memory.total), int(memory.available)

    values: dict[str, int] = {}
    try:
        with open("/proc/meminfo", encoding="ascii") as stream:
            for line in stream:
                key, separator, value = line.partition(":")
                if separator:
                    fields = value.strip().split()
                    if fields and fields[0].isdigit():
                        values[key] = int(fields[0]) * 1024
    except OSError:
        pass

    total = values.get("MemTotal", 0)
    available = values.get("MemAvailable", values.get("MemFree", 0))
    if total == 0:
        try:
            total = int(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES"))
            available = int(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_AVPHYS_PAGES"))
        except (AttributeError, OSError, ValueError):
            total = available = 0
    return total, min(available, total) if total else available


def system_snapshot() -> dict[str, Any]:
    if psutil is not None:
        cpu_count = psutil.cpu_count() or os.cpu_count() or 0
        memory_total, memory_available = _memory_stats()
        memory_percent = float(psutil.virtual_memory().percent)
    else:
        cpu_count = os.cpu_count() or 0
        memory_total, memory_available = _memory_stats()
        memory_percent = (
            round((memory_total - memory_available) / memory_total * 100, 1)
            if memory_total
            else 0.0
        )

    try:
        disk = shutil.disk_usage("/")
        disk_total, disk_free = int(disk.total), int(disk.free)
    except OSError:
        disk_total = disk_free = 0

    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "processor": platform.processor() or "Unavailable",
        "cpu_logical": cpu_count,
        "memory_total_bytes": memory_total,
        "memory_available_bytes": memory_available,
        "memory_percent": memory_percent,
        "disk_total_bytes": disk_total,
        "disk_free_bytes": disk_free,
        "disk_percent": (
            round((disk_total - disk_free) / disk_total * 100, 1) if disk_total else 0.0
        ),
        "diagnostics_backend": "psutil" if psutil is not None else "python-stdlib",
    }


def network_interfaces() -> list[dict[str, str]]:
    if psutil is not None:
        rows = []
        for name, addresses in psutil.net_if_addrs().items():
            for item in addresses:
                if item.family.name in {"AF_INET", "AF_INET6"}:
                    rows.append({
                        "interface": name,
                        "address": item.address,
                        "netmask": item.netmask or "",
                    })
        return rows

    # The standard library exposes interface names, but not their assigned
    # addresses. Keep this partial inventory explicit rather than guessing.
    try:
        interfaces = socket.if_nameindex()
    except (AttributeError, OSError):
        return []
    return [
        {"interface": name, "address": "", "netmask": ""}
        for _, name in interfaces
    ]
