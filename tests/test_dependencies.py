import json
import shutil
import subprocess

import pytest

from tool_h.services.dependencies import parse_audit_output, run_dependency_audit


def test_parse_audit_output_reports_vulnerabilities():
    raw = json.dumps({"dependencies": [
        {"name": "demo", "version": "1.0", "vulns": [
            {"id": "PYSEC-2025-1", "fix_versions": ["1.1"], "aliases": ["CVE-2025-0001"]}
        ]}
    ]})
    result = parse_audit_output(raw)
    assert result["dependencies_checked"] == 1
    assert result["vulnerability_count"] == 1
    assert result["vulnerabilities"][0]["id"] == "PYSEC-2025-1"


def test_parse_audit_output_handles_clean_environment():
    result = parse_audit_output(json.dumps({"dependencies": [{"name": "demo", "version": "1.0", "vulns": []}]}))
    assert result["vulnerability_count"] == 0


def test_dependency_audit_has_timeout_and_no_shell(monkeypatch):
    observed = {}
    monkeypatch.setattr(shutil, "which", lambda name: "/venv/bin/pip-audit")
    def fake_run(command, **kwargs):
        observed.update(kwargs)
        return subprocess.CompletedProcess(command, 0, stdout='{"dependencies":[]}', stderr="")
    monkeypatch.setattr(subprocess, "run", fake_run)
    result = run_dependency_audit(timeout=30)
    assert result["vulnerability_count"] == 0
    assert observed["shell"] is False
    assert observed["timeout"] == 30


def test_dependency_audit_reports_timeout(monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda name: "/venv/bin/pip-audit")
    def fake_run(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])
    monkeypatch.setattr(subprocess, "run", fake_run)
    with pytest.raises(RuntimeError, match="timed out"):
        run_dependency_audit(timeout=1)
