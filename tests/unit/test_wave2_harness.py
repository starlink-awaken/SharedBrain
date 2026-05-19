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
# Test Wave2 Harness ≡ Test
# 内涵 ≝ {Test, Wave2, Harness}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWave2Harness)}
# 功能 ⊢ {Test_Wave2, Wave2_Harness, Harness_Init}
# =============================================================================

"""
Tests for Wave 2-B — PRD-009 (Harness maturity radar) + PRD-010 (dynamic signals).

Tests:
  - test_compute_harness_signals_returns_dict
  - test_compute_harness_signals_agents_md_count_positive
  - test_compute_harness_signals_domain_count_positive
  - test_compute_harness_signals_roles_count_positive
  - test_compute_harness_signals_has_ruff_true
  - test_handle_harness_status_prints_level
  - test_handle_harness_status_json_output_valid
  - test_handle_harness_level_shows_evidence
  - test_harness_level_is_l3_or_higher
  - test_register_harness_parser_registers_command
  - test_no_static_domain_maturity_dict
"""


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

import argparse
import json
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]

from bin.bos_cli.harness import (
    _coerce_float,
    _coerce_int,
    _compute_dimension_scores,
    _compute_harness_signals,
    _determine_harness_level,
    handle_harness_level,
    handle_harness_status,
    register_harness_parser,
)

# ---------------------------------------------------------------------------
# Signal computation tests
# ---------------------------------------------------------------------------


def test_compute_harness_signals_returns_dict():
    """_compute_harness_signals must return a dict with required keys."""
    signals = _compute_harness_signals(_project_root)
    assert isinstance(signals, dict)
    required_keys = {
        "agents_md_count",
        "test_count",
        "domain_count",
        "plugin_count",
        "fact_graph_entries",
        "memory_entries",
        "roles_count",
        "has_ci",
        "has_ruff",
    }
    assert required_keys.issubset(signals.keys()), f"Missing keys: {required_keys - signals.keys()}"


def test_compute_harness_signals_agents_md_count_positive():
    """AGENTS.md files must be present in the live project (≥1)."""
    signals = _compute_harness_signals(_project_root)
    assert int(signals["agents_md_count"]) >= 1, "Expected at least one AGENTS.md file"


def test_compute_harness_signals_domain_count_positive():
    """Live domain count must be ≥ 1 from organs/D-*/ directories."""
    signals = _compute_harness_signals(_project_root)
    assert int(signals["domain_count"]) >= 1, "Expected at least one D-* domain in organs/"


def test_compute_harness_signals_roles_count_positive():
    """config/roles/ must contain at least one role .md file."""
    signals = _compute_harness_signals(_project_root)
    assert int(signals["roles_count"]) >= 1, "Expected at least one role .md file"


def test_compute_harness_signals_has_ruff_true():
    """pyproject.toml must reference ruff (has_ruff=True)."""
    signals = _compute_harness_signals(_project_root)
    assert signals["has_ruff"] is True, "Expected has_ruff=True (ruff in pyproject.toml)"


def test_compute_harness_signals_has_ci_true():
    """GitHub workflows directory must exist (has_ci=True)."""
    signals = _compute_harness_signals(_project_root)
    assert signals["has_ci"] is True, "Expected has_ci=True (.github/workflows/ exists)"


def test_compute_harness_signals_test_count_positive():
    """tests/unit/ must contain at least one test_*.py file."""
    signals = _compute_harness_signals(_project_root)
    assert int(signals["test_count"]) >= 1, "Expected at least one unit test file"


def test_compute_harness_signals_uses_memory_exports_when_live_db_absent(tmp_path: Path):
    """Committed MEMORY exports should count as persistent-memory evidence in clean worktrees."""
    (tmp_path / "MEMORY").mkdir()
    (tmp_path / "MEMORY" / "session-export.md").write_text("memory export")

    signals = _compute_harness_signals(tmp_path)

    assert int(signals["memory_entries"]) >= 1, "Expected committed MEMORY exports to count"

    promoted = {
        **signals,
        "agents_md_count": 1,
        "test_count": 10,
        "domain_count": 3,
        "roles_count": 3,
        "has_ci": True,
        "has_ruff": True,
    }
    dims = _compute_dimension_scores(promoted)
    level, _ = _determine_harness_level(promoted, dims)
    assert level == "L3"


def test_compute_harness_signals_ignores_empty_holo_memory_dir_for_fallback(tmp_path: Path):
    """An empty holo_memory directory must not suppress committed MEMORY export fallback."""
    (tmp_path / "data" / "holo_memory").mkdir(parents=True)
    (tmp_path / "MEMORY").mkdir()
    (tmp_path / "MEMORY" / "session-export.md").write_text("memory export")

    signals = _compute_harness_signals(tmp_path)

    assert int(signals["memory_entries"]) >= 1, "Expected MEMORY exports to win over empty holo dir"


# ---------------------------------------------------------------------------
# handle_harness_status tests
# ---------------------------------------------------------------------------


def test_handle_harness_status_prints_level(capsys):
    """handle_harness_status must print 'HARNESS LEVEL:' in output."""
    args = argparse.Namespace(json=False)
    handle_harness_status(args)
    captured = capsys.readouterr()
    assert "HARNESS LEVEL:" in captured.out, "Expected 'HARNESS LEVEL:' in output"


def test_handle_harness_status_json_output_valid(capsys):
    """handle_harness_status --json must produce valid JSON with required fields."""
    args = argparse.Namespace(json=True)
    handle_harness_status(args)
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "signals" in data
    assert "dimensions" in data
    assert "harness_level" in data
    assert "progress_to_next_pct" in data
    assert data["harness_level"].startswith("L")


def test_handle_harness_status_shows_radar_table(capsys):
    """handle_harness_status (no --json) must display the radar table header."""
    args = argparse.Namespace(json=False)
    handle_harness_status(args)
    captured = capsys.readouterr()
    assert "B-OS Harness Maturity" in captured.out
    assert "Context Density" in captured.out


# ---------------------------------------------------------------------------
# handle_harness_level tests
# ---------------------------------------------------------------------------


def test_handle_harness_level_shows_evidence(capsys):
    """handle_harness_level must show Harness Level and ✅ evidence lines."""
    args = argparse.Namespace()
    handle_harness_level(args)
    captured = capsys.readouterr()
    assert "Harness Level:" in captured.out
    assert "✅" in captured.out


def test_harness_level_is_l3_or_higher():
    """B-OS must be at L3 or higher based on live signals."""
    signals = _compute_harness_signals(_project_root)
    dims = _compute_dimension_scores(signals)
    level, _ = _determine_harness_level(signals, dims)
    level_num = int(level[1])
    assert level_num >= 3, f"Expected harness level ≥ L3, got {level}"


# ---------------------------------------------------------------------------
# Parser registration tests
# ---------------------------------------------------------------------------


def test_register_harness_parser_registers_command():
    """register_harness_parser must register 'harness' in the subparsers."""
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    register_harness_parser(subparsers)
    # Parse 'harness status' — should not raise
    args = parser.parse_args(["harness", "status"])
    assert args.command == "harness"


def test_register_harness_parser_level_subcommand():
    """register_harness_parser must register 'harness level' subcommand."""
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    register_harness_parser(subparsers)
    args = parser.parse_args(["harness", "level"])
    assert args.command == "harness"
    assert args.harness_cmd == "level"


def test_register_harness_parser_json_flag():
    """harness status must accept --json flag."""
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")
    register_harness_parser(subparsers)
    args = parser.parse_args(["harness", "status", "--json"])
    assert args.json is True


def test_coerce_float_accepts_numeric_strings():
    assert _coerce_float("12.5") == 12.5


def test_coerce_float_falls_back_for_invalid_objects():
    assert _coerce_float(object(), default=2.5) == 2.5


def test_coerce_int_accepts_floats():
    assert _coerce_int(9.8) == 9


# ---------------------------------------------------------------------------
# PRD-010: No static _DOMAIN_MATURITY dict in status.py
# ---------------------------------------------------------------------------


def test_no_static_domain_maturity_dict():
    """status.py must NOT contain the static _DOMAIN_MATURITY dict (PRD-010 compliance)."""
    status_path = _project_root / "bin" / "bos_cli" / "status.py"
    source = status_path.read_text()
    # The variable must no longer be defined as a static module-level dict
    # (it was _DOMAIN_MATURITY: dict[str, dict...] = { ... })
    assert "_DOMAIN_MATURITY: dict" not in source, (
        "status.py still contains a static _DOMAIN_MATURITY dict — PRD-010 requires dynamic computation"
    )


def test_status_has_dynamic_domain_function():
    """status.py must contain _compute_domain_maturity function (PRD-010 dynamic replacement)."""
    status_path = _project_root / "bin" / "bos_cli" / "status.py"
    source = status_path.read_text()
    assert "_compute_domain_maturity" in source, (
        "status.py must have _compute_domain_maturity() for dynamic domain data"
    )
