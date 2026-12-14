from __future__ import annotations
import json
from datetime import datetime,timezone
from pathlib import Path
from typing import Any

def export_json(kind:str,result:dict[str,Any],directory:Path)->Path:
    if not kind.replace("-","").replace("_","").isalnum(): raise ValueError("Invalid report name.")
    directory.mkdir(parents=True,exist_ok=True,mode=0o700)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"); path=directory/f"{kind}-{stamp}.json"
    with path.open("x",encoding="utf-8") as handle: json.dump({"tool":"TOOL-H","kind":kind,"created_utc":stamp,"result":result},handle,indent=2); handle.write("\\n")
    try: path.chmod(0o600)
    except OSError: pass
    return path
