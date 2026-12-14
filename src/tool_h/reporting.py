from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

def export_json(kind: str, result: dict[str, Any], directory: Path) -> Path:
    if not kind.replace('-', '').replace('_', '').isalnum():
        raise ValueError('Invalid report name.')
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    destination = directory / f'{kind}-{stamp}.json'
    payload = {'tool': 'TOOL-H', 'kind': kind, 'created_utc': stamp, 'result': result}
    with destination.open('x', encoding='utf-8') as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=True)
        handle.write('\n')
    try:
        destination.chmod(0o600)
    except OSError:
        pass
    return destination
