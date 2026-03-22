"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from __future__ import annotations

import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ROOT_RUNTIME_ARTIFACTS = (
    ":memory:",
    "messages.db",
    ".bos_daemon.pid",
)


def _run_git(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=PROJECT_ROOT,
        input=stdin,
        text=True,
        capture_output=True,
        check=False,
        timeout=30,
    )


def test_root_runtime_artifacts_are_ignored_by_git() -> None:
    for path in ROOT_RUNTIME_ARTIFACTS:
        result = _run_git("check-ignore", "-v", "--stdin", stdin=f"{path}\n")
        assert result.returncode == 0, f"{path} should be ignored\nSTDERR:\n{result.stderr}"
        assert path in result.stdout, result.stdout


def test_root_runtime_artifacts_are_not_tracked() -> None:
    result = _run_git("ls-files", "--", *ROOT_RUNTIME_ARTIFACTS)
    tracked = [line for line in result.stdout.splitlines() if line]
    assert tracked == [], f"runtime artifacts must stay untracked: {tracked}"
