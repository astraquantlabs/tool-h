from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any


def run_self_tests(timeout: int = 120) -> dict[str, Any]:
    if not 1 <= timeout <= 300:
        raise ValueError("Timeout must be between 1 and 300 seconds.")
    project_root = Path(__file__).resolve().parents[3]
    if not (project_root / "tests").is_dir():
        raise RuntimeError("Project tests are not present in this installation.")
    command = [sys.executable, "-m", "pytest", "-q"]
    try:
        completed = subprocess.run(
            command,
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            shell=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Self-test suite timed out.") from exc
    except OSError as exc:
        raise RuntimeError(f"Could not start self-test suite: {exc}") from exc
    return {
        "returncode": completed.returncode,
        "passed": completed.returncode == 0,
        "stdout": completed.stdout[-12000:],
        "stderr": completed.stderr[-4000:],
    }
