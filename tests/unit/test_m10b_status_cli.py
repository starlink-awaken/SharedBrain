from __future__ import annotations

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: Tests for bos status global health dashboard (Phase 10B).
Tags:
  - test
  - cli
  - status
  - phase-10b
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10b Status Cli ≡ Test
# 内涵 ≝ {Test, M10b, Status, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10bStatusCli)}
# 功能 ⊢ {Test_M10b, M10b_Status, Status_Init}
# =============================================================================

# =============================================================================
# test_m10b_status_cli — Unit tests for bos status global health dashboard
# =============================================================================

import argparse
import json
from pathlib import Path

import pytest

_project_root = Path(__file__).resolve().parents[2]

from bin.bos_cli.status import (
    _coerce_int,
    _progress_bar,
    collect_system_status,
    handle_bos_status,
    register_status_parser,
)

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _make_args(**kwargs) -> argparse.Namespace:  # noqa: ANN001
    defaults: dict[str, object] = {"json": False, "verbose": False}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def _expected_domain_count() -> int:
    seen: set[str] = set()
    for path in (_project_root / "organs").iterdir():
        if path.is_dir() and (path.name.startswith("D-") or path.name.startswith("D_")):
            seen.add(path.name.replace("_", "-"))
    return len(seen)


# ---------------------------------------------------------------------------
# 1. collect_system_status
# ---------------------------------------------------------------------------


class TestCollectSystemStatus:
    """collect_system_status always returns a valid dict."""

    def test_returns_dict(self) -> None:
        data = collect_system_status()
        assert isinstance(data, dict)

    def test_has_health_key(self) -> None:
        data = collect_system_status()
        assert "health" in data

    def test_health_is_healthy_or_degraded(self) -> None:
        data = collect_system_status()
        assert data["health"] in ("HEALTHY", "DEGRADED")

    def test_has_domains_key(self) -> None:
        data = collect_system_status()
        assert "domains" in data
        assert isinstance(data["domains"], list)

    def test_domains_count_matches_active(self) -> None:
        data = collect_system_status()
        assert len(data["domains"]) == data["domains_total"]  # type: ignore[arg-type]
        assert data["domains_active"] <= data["domains_total"]  # type: ignore[operator]

    def test_has_alerts_key(self) -> None:
        data = collect_system_status()
        assert "alerts" in data

    def test_has_workers_key(self) -> None:
        data = collect_system_status()
        assert "workers" in data

    def test_domains_have_required_fields(self) -> None:
        data = collect_system_status()
        for domain in data["domains"]:  # type: ignore[union-attr]
            assert "name" in domain
            assert "maturity_pct" in domain
            assert "bar" in domain

    def test_verbose_adds_probes(self) -> None:
        data = collect_system_status(verbose=True)
        assert "probes" in data

    def test_non_verbose_no_probes(self) -> None:
        data = collect_system_status(verbose=False)
        assert "probes" not in data

    def test_graceful_degradation_never_raises(self) -> None:
        """Must never raise even if subsystems unavailable."""
        data = collect_system_status()
        assert data is not None

    def test_domains_total_matches_filesystem(self) -> None:
        data = collect_system_status()
        expected = _expected_domain_count()
        assert data["domains_total"] == expected  # type: ignore[comparison-overlap]
        assert data["domains_active"] <= expected  # type: ignore[operator]


# ---------------------------------------------------------------------------
# 2. handle_bos_status
# ---------------------------------------------------------------------------


class TestHandleBosStatus:
    """handle_bos_status output tests."""

    def test_status_runs_without_error(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args()
        handle_bos_status(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_status_json_returns_valid_json(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(**{"json": True})
        handle_bos_status(args)
        out = capsys.readouterr().out
        data = json.loads(out)
        assert isinstance(data, dict)

    def test_status_json_contains_health(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(**{"json": True})
        handle_bos_status(args)
        out = capsys.readouterr().out
        data = json.loads(out)
        assert "health" in data

    def test_status_json_contains_domains(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(**{"json": True})
        handle_bos_status(args)
        out = capsys.readouterr().out
        data = json.loads(out)
        assert "domains" in data

    def test_status_human_contains_health(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args()
        handle_bos_status(args)
        out = capsys.readouterr().out
        assert "Health" in out or "HEALTHY" in out or "DEGRADED" in out

    def test_status_human_contains_domains(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args()
        handle_bos_status(args)
        out = capsys.readouterr().out
        assert "Domain" in out

    def test_status_verbose_shows_details(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(verbose=True)
        handle_bos_status(args)
        out = capsys.readouterr().out
        assert len(out) > 200

    def test_status_no_daemon_required(self, capsys: pytest.CaptureFixture) -> None:
        """Status should work without any daemon running."""
        args = _make_args()
        handle_bos_status(args)  # Must not raise

    def test_status_contains_uptime(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args()
        handle_bos_status(args)
        out = capsys.readouterr().out
        assert "Uptime" in out or "uptime" in out or "running" in out

    def test_status_contains_tests(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args()
        handle_bos_status(args)
        out = capsys.readouterr().out
        assert "Test" in out or "test" in out or "5" in out


# ---------------------------------------------------------------------------
# 3. Parser registration
# ---------------------------------------------------------------------------


class TestStatusParserRegistration:
    """Status parser registers correctly."""

    def test_register_adds_status_command(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_status_parser(sub)
        args = main_p.parse_args(["status"])
        assert args.command == "status"

    def test_status_json_flag(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_status_parser(sub)
        args = main_p.parse_args(["status", "--json"])
        assert args.json is True

    def test_status_verbose_flag(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_status_parser(sub)
        args = main_p.parse_args(["status", "--verbose"])
        assert args.verbose is True


# ---------------------------------------------------------------------------
# 4. Progress bar utility
# ---------------------------------------------------------------------------


class TestProgressBar:
    """_progress_bar helper."""

    def test_full_bar(self) -> None:
        bar = _progress_bar(100)
        assert "█" in bar
        assert "░" not in bar

    def test_empty_bar(self) -> None:
        bar = _progress_bar(0)
        assert "░" in bar
        assert "█" not in bar

    def test_half_bar(self) -> None:
        bar = _progress_bar(50)
        assert "█" in bar
        assert "░" in bar

    def test_bar_width(self) -> None:
        bar = _progress_bar(70, width=10)
        assert len(bar) == 10


class TestCoerceInt:
    """_coerce_int helper."""

    def test_accepts_numeric_strings(self) -> None:
        assert _coerce_int("7") == 7

    def test_accepts_numbers(self) -> None:
        assert _coerce_int(3.9) == 3

    def test_falls_back_for_invalid_objects(self) -> None:
        assert _coerce_int(object(), default=11) == 11
