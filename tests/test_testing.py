import subprocess

import pytest

from tool_h.services.testing import run_self_tests


def test_self_test_runner_uses_fixed_pytest_command(monkeypatch):
    observed = {}
    def fake_run(command, **kwargs):
        observed["command"] = command
        observed["kwargs"] = kwargs
        return subprocess.CompletedProcess(command, 0, stdout="3 passed", stderr="")
    monkeypatch.setattr(subprocess, "run", fake_run)
    result = run_self_tests()
    assert result["returncode"] == 0
    assert observed["command"][-2:] == ["pytest", "-q"]
    assert observed["kwargs"]["shell"] is False


def test_self_test_runner_surfaces_timeout(monkeypatch):
    def fake_run(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])
    monkeypatch.setattr(subprocess, "run", fake_run)
    with pytest.raises(RuntimeError, match="timed out"):
        run_self_tests(timeout=1)
