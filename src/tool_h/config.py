from __future__ import annotations
import os
from pathlib import Path

def data_dir() -> Path:
    raw = os.environ.get("TOOL_H_DATA_DIR")
    path = Path(raw).expanduser() if raw else Path.home() / ".local/share/tool-h"
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    try: path.chmod(0o700)
    except OSError: pass
    return path

def database_path() -> Path:
    return data_dir() / "tool-h.sqlite3"
