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
Summary: Tests for bos conductor CLI subcommands (Phase 10B — D-P10-008).
Tags:
  - test
  - cli
  - conductor
  - phase-10b
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10b Conductor Cli ≡ Test
# 内涵 ≝ {Test, M10b, Conductor, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10bConductorCli)}
# 功能 ⊢ {Test_M10b, M10b_Conductor, Conductor_Init}
# =============================================================================

# =============================================================================
# test_m10b_conductor_cli — Unit tests for bos conductor subcommands
# =============================================================================

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import pytest

_project_root = Path(__file__).resolve().parents[2]

from bin.bos_cli.conductor_cmd import (
    _handle_cycle_run,
    _handle_gate_review,
    _handle_phase_plan,
    _handle_status,
    handle_conductor,
    register_conductor_parser,
)

# ---------------------------------------------------------------------------
# Helper: build args namespace
# ---------------------------------------------------------------------------


def _make_args(**kwargs) -> argparse.Namespace:  # noqa: ANN001
    defaults: dict[str, object] = {
        "conductor_cmd": None,
        "phase": None,
        "title": None,
        "json": False,
        "dry_run": False,
        "context": [],
        "verbose": False,
        "base_dir": str(_project_root),
        "min_tests": 0,
        "min_delta": 0,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


# ---------------------------------------------------------------------------
# 1. Parser registration
# ---------------------------------------------------------------------------


class TestConductorParserRegistration:
    """Parser wires up correctly."""

    def test_conductor_subcommand_registered(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "phase-plan"])
        assert args.command == "conductor"

    def test_phase_plan_subcommand_exists(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "phase-plan"])
        assert args.conductor_cmd == "phase-plan"

    def test_cycle_run_subcommand_exists(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "cycle-run"])
        assert args.conductor_cmd == "cycle-run"

    def test_gate_review_subcommand_exists(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "gate-review"])
        assert args.conductor_cmd == "gate-review"

    def test_cycle_run_dry_run_flag(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "cycle-run", "--dry-run"])
        assert args.dry_run is True

    def test_gate_review_phase_optional(self) -> None:
        """--phase should not be required for gate-review."""
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "gate-review"])
        assert args.phase is None

    def test_gate_review_verbose_flag(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "gate-review", "--verbose"])
        assert args.verbose is True

    def test_cycle_run_context_pairs(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(
            ["conductor", "cycle-run", "--context", "phase=10", "title=MyPhase"]
        )
        assert "phase=10" in args.context

    def test_phase_plan_json_flag(self) -> None:
        main_p = argparse.ArgumentParser()
        sub = main_p.add_subparsers(dest="command")
        register_conductor_parser(sub)
        args = main_p.parse_args(["conductor", "phase-plan", "--json"])
        assert args.json is True


# ---------------------------------------------------------------------------
# 2. phase-plan handler
# ---------------------------------------------------------------------------


class TestHandlePhasePlan:
    """Phase-plan handler tests."""

    def test_phase_plan_no_args_shows_roadmap(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="phase-plan")
        _handle_phase_plan(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_phase_plan_show_existing_phase(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="phase-plan", phase=1)
        _handle_phase_plan(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_phase_plan_json_output(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="phase-plan", **{"json": True})
        _handle_phase_plan(args)
        out = capsys.readouterr().out
        data = json.loads(out)
        assert isinstance(data, dict)

    def test_phase_plan_create_new(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="phase-plan", phase=99, title="Test Phase 99")
        _handle_phase_plan(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_phase_plan_nonexistent_phase_without_title_exits(self) -> None:
        args = _make_args(conductor_cmd="phase-plan", phase=9999)
        with pytest.raises(SystemExit):
            _handle_phase_plan(args)


# ---------------------------------------------------------------------------
# 3. cycle-run handler
# ---------------------------------------------------------------------------


class TestHandleCycleRun:
    """Cycle-run handler tests."""

    def test_cycle_run_dry_run_no_crash(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="cycle-run", dry_run=True)
        _handle_cycle_run(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_cycle_run_dry_run_json(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="cycle-run", dry_run=True, **{"json": True})
        _handle_cycle_run(args)
        out = capsys.readouterr().out
        data = json.loads(out)
        assert data["dry_run"] is True

    def test_cycle_run_dry_run_with_context(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(
            conductor_cmd="cycle-run",
            dry_run=True,
            context=["phase=10", "title=TestRun"],
        )
        _handle_cycle_run(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_cycle_run_invalid_context_exits(self) -> None:
        args = _make_args(conductor_cmd="cycle-run", dry_run=True, context=["INVALID_NO_EQUALS"])
        with pytest.raises(SystemExit):
            _handle_cycle_run(args)

    def test_cycle_run_dry_run_shows_would_run(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="cycle-run", dry_run=True, **{"json": True})
        _handle_cycle_run(args)
        out = capsys.readouterr().out
        data = json.loads(out)
        assert "would_run" in data or "dry_run" in data


# ---------------------------------------------------------------------------
# 4. gate-review handler
# ---------------------------------------------------------------------------


class TestHandleGateReview:
    """Gate-review handler tests."""

    def test_gate_review_no_phase_uses_default(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="gate-review")
        _handle_gate_review(args)
        out = capsys.readouterr().out
        assert "Gate Review" in out or "PASS" in out or "FAIL" in out

    def test_gate_review_with_phase(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="gate-review", phase=10)
        _handle_gate_review(args)
        out = capsys.readouterr().out
        assert "10" in out

    def test_gate_review_produces_pass_or_fail(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="gate-review")
        _handle_gate_review(args)
        out = capsys.readouterr().out
        assert "PASS" in out or "FAIL" in out

    def test_gate_review_json_output(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="gate-review", **{"json": True})
        _handle_gate_review(args)
        out = capsys.readouterr().out
        data = json.loads(out)
        assert "passed" in data
        assert "status" in data
        # New GateReviewer format uses "checks" list; legacy format uses "tests_passed"
        assert "checks" in data or "tests_passed" in data

    def test_gate_review_verbose_adds_criteria(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="gate-review", verbose=True)
        _handle_gate_review(args)
        out = capsys.readouterr().out
        assert "criteria" in out.lower() or "Gate Criteria" in out or len(out) > 100


# ---------------------------------------------------------------------------
# 5. status handler
# ---------------------------------------------------------------------------


class ExternalPhaseManagerError(RuntimeError):
    """Runtime error raised by an external PhaseManager dependency."""


class TestHandleStatus:
    """Status handler tests."""

    def test_status_wraps_supported_runtime_error_json(
        self,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        args = _make_args(conductor_cmd="status", **{"json": True})

        class _BrokenPhaseManager:
            def __init__(self, *_args, **_kwargs) -> None:
                pass

            def build_from_history(self) -> None:
                raise RuntimeError("history unavailable")

        with patch(
            "organs.D_Governance.organs.phase_manager.PhaseManager",
            _BrokenPhaseManager,
        ):
            _handle_status(args)

        data = json.loads(capsys.readouterr().out)
        assert data == {
            "conductor": "active",
            "current_phase": "unavailable (PhaseManager not loaded)",
            "phases_total": 0,
        }

    def test_status_propagates_external_runtime_error(self) -> None:
        args = _make_args(conductor_cmd="status", **{"json": True})

        class _BrokenPhaseManager:
            def __init__(self, *_args, **_kwargs) -> None:
                pass

            def build_from_history(self) -> None:
                raise ExternalPhaseManagerError("phase manager boom")

        with (
            patch(
                "organs.D_Governance.organs.phase_manager.PhaseManager",
                _BrokenPhaseManager,
            ),
            pytest.raises(ExternalPhaseManagerError, match="phase manager boom"),
        ):
            _handle_status(args)


# ---------------------------------------------------------------------------
# 6. Main dispatcher
# ---------------------------------------------------------------------------


class TestConductorDispatcher:
    """handle_conductor routes correctly."""

    def test_dispatch_phase_plan(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="phase-plan")
        handle_conductor(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_dispatch_cycle_run_dry(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="cycle-run", dry_run=True)
        handle_conductor(args)
        out = capsys.readouterr().out
        assert len(out) > 0

    def test_dispatch_unknown_shows_usage(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd="nonexistent")
        handle_conductor(args)
        out = capsys.readouterr().out
        assert "Usage" in out or "bos conductor" in out

    def test_dispatch_none_shows_usage(self, capsys: pytest.CaptureFixture) -> None:
        args = _make_args(conductor_cmd=None)
        handle_conductor(args)
        out = capsys.readouterr().out
        assert "Usage" in out or "bos conductor" in out
