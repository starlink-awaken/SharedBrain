from __future__ import annotations

import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUN_ALL_SCRIPT = PROJECT_ROOT / "demos" / "RUN_ALL.sh"


def test_run_all_shell_can_list_available_demo_steps() -> None:
    result = subprocess.run(  # noqa: S603
        ["bash", str(RUN_ALL_SCRIPT), "--list"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "Available demo steps:" in result.stdout
    assert "- governance-cockpit" in result.stdout


def test_run_all_shell_can_run_only_governance_cockpit() -> None:
    result = subprocess.run(  # noqa: S603
        ["bash", str(RUN_ALL_SCRIPT), "--only", "governance-cockpit"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "▶ governance-cockpit" in result.stdout
    assert "Governance Cockpit Demo Runner" in result.stdout
    assert "Total: 1 passed, 0 failed, 0 skipped" in result.stdout
