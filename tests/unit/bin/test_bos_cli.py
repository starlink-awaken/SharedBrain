# ---
# domain: bin
# layer: test
# status: active
# ---
"""Unit tests for bin/bos_cli.py."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from os import environ
from pathlib import Path

import pytest

_CLI = Path(__file__).parents[3] / "bin" / "bos_cli.py"


def _load_cli_module():
    spec = importlib.util.spec_from_file_location("legacy_bos_cli_shim", _CLI)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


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


@pytest.mark.skip(reason="Shim no longer exposes _load_version")
def test_cli_load_version() -> None:
    """_load_version() returns a non-empty string."""
    sys.path.insert(0, str(_CLI.parent))
    import importlib

    spec = importlib.util.spec_from_file_location("bos_cli", _CLI)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    version = mod._load_version()
    assert isinstance(version, str)
    assert len(version) > 0


@pytest.mark.skip(reason="Shim no longer exposes _get")
def test_cli_get_unreachable() -> None:
    """_get() returns a dict with 'error' key when daemon is down."""
    import importlib

    spec = importlib.util.spec_from_file_location("bos_cli", _CLI)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    result = mod._get("/anything", port=19999)
    assert isinstance(result, dict)
    assert "error" in result
