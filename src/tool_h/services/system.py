from __future__ import annotations
import platform
from typing import Any
import psutil

def system_snapshot() -> dict[str, Any]:
    mem, disk = psutil.virtual_memory(), psutil.disk_usage("/")
    return {"platform":platform.platform(),"python":platform.python_version(),"processor":platform.processor() or "Unavailable","cpu_logical":psutil.cpu_count() or 0,"memory_total_bytes":mem.total,"memory_available_bytes":mem.available,"memory_percent":mem.percent,"disk_total_bytes":disk.total,"disk_free_bytes":disk.free,"disk_percent":disk.percent}

def network_interfaces() -> list[dict[str,str]]:
    rows=[]
    for name, addresses in psutil.net_if_addrs().items():
        for item in addresses:
            if item.family.name in {"AF_INET","AF_INET6"}: rows.append({"interface":name,"address":item.address,"netmask":item.netmask or ""})
    return rows
