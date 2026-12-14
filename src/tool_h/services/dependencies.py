from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any


def parse_audit_output(raw: str) -> dict[str, Any]:
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError("The dependency auditor returned invalid JSON.") from exc
    dependencies = payload.get("dependencies")
    if not isinstance(dependencies, list):
        raise RuntimeError("The dependency auditor response has no dependency list.")

    vulnerabilities: list[dict[str, Any]] = []
    for dependency in dependencies:
        if not isinstance(dependency, dict):
            continue
        for vulnerability in dependency.get("vulns", []):
            if not isinstance(vulnerability, dict):
                continue
            vulnerabilities.append({
                "package": str(dependency.get("name", "unknown")),
                "installed_version": str(dependency.get("version", "unknown")),
                "id": str(vulnerability.get("id", "unknown")),
                "aliases": list(vulnerability.get("aliases") or []),
                "fix_versions": list(vulnerability.get("fix_versions") or []),
            })

    return {
        "dependencies_checked": len(dependencies),
        "vulnerability_count": len(vulnerabilities),
        "vulnerabilities": vulnerabilities,
        "source": "pip-audit / Python Packaging Advisory Database",
    }


def run_dependency_audit(timeout: int = 120) -> dict[str, Any]:
    if not 1 <= timeout <= 300:
        raise ValueError("Timeout must be between 1 and 300 seconds.")
    executable = shutil.which("pip-audit")
    if executable is None:
        raise RuntimeError("pip-audit is not installed. Install TOOL-H with: pip install -e '.[security]'")

    command = [executable, "--format", "json", "--progress-spinner", "off"]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            shell=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Dependency audit timed out.") from exc
    except OSError as exc:
        raise RuntimeError(f"Could not start dependency auditor: {exc}") from exc

    if completed.returncode not in (0, 1):
        detail = completed.stderr.strip()[:500] or "No diagnostic was provided."
        raise RuntimeError(f"Dependency audit failed: {detail}")
    return parse_audit_output(completed.stdout)
