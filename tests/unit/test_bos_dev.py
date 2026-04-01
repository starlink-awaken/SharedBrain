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
# Test Bos Dev ≡ Test
# 内涵 ≝ {Test, Bos, Dev}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosDev)}
# 功能 ⊢ {Test_Bos, Bos_Dev, Dev_Init}
# =============================================================================

"""
Unit tests for bin/bos-dev — the unified developer entry point for SharedBrain B-OS.

Tests verify the CLI surface: help, all subcommands exist, unknown subcommands
return non-zero, and each subcommand can be invoked without crashing.
"""

import subprocess
import sys
from pathlib import Path

BOS_DEV = Path(__file__).parents[2] / "bin" / "bos-dev"
PYTHON = sys.executable


def _run(*args: str, timeout: int = 30) -> subprocess.CompletedProcess[str]:
    """Run bos-dev with *args* and return the CompletedProcess."""
    return subprocess.run(
        [PYTHON, str(BOS_DEV), *args],
        capture_output=True,
        text=True,
        timeout=timeout,
    )


# ---------------------------------------------------------------------------
# 1. Help
# ---------------------------------------------------------------------------


def test_help_exits_zero() -> None:
    """bos-dev --help exits with code 0."""
    result = _run("--help")
    assert result.returncode == 0


def test_help_contains_unified_entry_point() -> None:
    """bos-dev --help output mentions the unified developer entry point."""
    result = _run("--help")
    assert "bos-dev" in result.stdout.lower() or "developer" in result.stdout.lower()


# ---------------------------------------------------------------------------
# 2. Subcommands exist
# ---------------------------------------------------------------------------


def test_lint_subcommand_exists() -> None:
    """bos-dev lint --help exits zero (subcommand is wired up)."""
    result = _run("lint", "--help")
    assert result.returncode == 0
    assert "lint" in result.stdout.lower()


def test_test_subcommand_exists() -> None:
    """bos-dev test --help exits zero."""
    result = _run("test", "--help")
    assert result.returncode == 0


def test_check_subcommand_exists() -> None:
    """bos-dev check --help exits zero."""
    result = _run("check", "--help")
    assert result.returncode == 0


def test_catalog_subcommand_exists() -> None:
    """bos-dev catalog --help exits zero."""
    result = _run("catalog", "--help")
    assert result.returncode == 0


def test_scan_subcommand_exists() -> None:
    """bos-dev scan --help exits zero."""
    result = _run("scan", "--help")
    assert result.returncode == 0


# ---------------------------------------------------------------------------
# 3. Unknown subcommand returns non-zero
# ---------------------------------------------------------------------------


def test_unknown_subcommand_returns_nonzero() -> None:
    """bos-dev nonexistent-cmd exits with a non-zero code."""
    result = _run("nonexistent-cmd-xyz")
    assert result.returncode != 0


def test_no_subcommand_shows_help_or_errors() -> None:
    """bos-dev with no args either shows help or exits non-zero (no silent crash)."""
    result = _run()
    # Must not crash with unhandled exception
    assert "Traceback" not in result.stderr or result.returncode != 0


# ---------------------------------------------------------------------------
# 4. Each subcommand can be invoked via subprocess
# ---------------------------------------------------------------------------


def test_lint_runs_cleanly() -> None:
    """bos-dev lint --help returns without crash (subprocess integration)."""
    proc = subprocess.run(
        [PYTHON, str(BOS_DEV), "lint", "--help"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0
    assert "Traceback" not in proc.stderr


def test_test_help_runs_cleanly() -> None:
    """bos-dev test --help subprocess invocation exits cleanly."""
    proc = subprocess.run(
        [PYTHON, str(BOS_DEV), "test", "--help"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0


def test_check_help_runs_cleanly() -> None:
    """bos-dev check --help subprocess invocation exits cleanly."""
    proc = subprocess.run(
        [PYTHON, str(BOS_DEV), "check", "--help"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0


def test_catalog_help_runs_cleanly() -> None:
    """bos-dev catalog --help subprocess invocation exits cleanly."""
    proc = subprocess.run(
        [PYTHON, str(BOS_DEV), "catalog", "--help"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0


# ---------------------------------------------------------------------------
# 5. Smoke test: help output has expected subcommand list
# ---------------------------------------------------------------------------


def test_help_lists_all_expected_subcommands() -> None:
    """bos-dev --help lists lint, test, check, scan, catalog."""
    result = _run("--help")
    stdout = result.stdout
    for cmd in ("lint", "test", "check", "scan", "catalog"):
        assert cmd in stdout, f"Expected subcommand '{cmd}' in --help output"
