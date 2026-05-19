from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bos Cli ≡ Test
# 内涵 ≝ {Test, Bos, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosCli)}
# 功能 ⊢ {Test_Bos, Bos_Cli, Cli_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---
"""Unit tests for bin/bos_cli.py."""


import subprocess
import sys
from os import environ
from pathlib import Path

import pytest

from tests.unit.bootstrap import load_module_from_path

_CLI = Path(__file__).parents[3] / "bin" / "bos_cli.py"


def _load_cli_module():
    return load_module_from_path("legacy_bos_cli_shim", _CLI)


def _run(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    child_env = dict(environ)
    if env:
        child_env.update(env)
    return subprocess.run(
        [sys.executable, str(_CLI), *args],
        capture_output=True,
        env=child_env,
        text=True,
    )


def test_cli_help_exits_zero() -> None:
    result = _run("--help")
    assert result.returncode == 0
    assert "WARNING" in result.stdout or "WARNING" in result.stderr


def test_cli_version_exits_zero() -> None:
    """version subcommand always exits 0."""
    result = _run("version")
    assert result.returncode == 0
    # Match 'B-OS vX.Y.Z' or similar
    assert "B-OS" in result.stdout


def test_cli_redirect_import_failure_exits_one(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    module = _load_cli_module()

    def _boom(*_args, **_kwargs):
        raise ImportError("synthetic redirect failure")

    monkeypatch.setattr(module.runpy, "run_module", _boom)

    with pytest.raises(SystemExit) as excinfo:
        module.main()

    assert excinfo.value.code == 1
    output = capsys.readouterr().out
    assert "WARNING" in output
    assert "Error redirecting to advanced CLI" in output


@pytest.mark.skip(reason="Advanced backend has different exit behavior for offline status")
def test_cli_status_offline() -> None:
    """status exits nonzero when daemon is unreachable."""
    result = _run("status", env={"BOS_DAEMON_URL": "http://127.0.0.1:19999"})
    assert result.returncode != 0
    assert "ERROR" in result.stderr

