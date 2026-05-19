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
# Test Nks Demo Exception Governance ≡ Test
# 内涵 ≝ {Test, Nks, Demo, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestNksDemoExceptionGovernance)}
# 功能 ⊢ {Test_Nks, Nks_Demo, Demo_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

import bin.examples.nks_demo as nks_demo


class ExternalDemoRuntimeError(RuntimeError):
    """RuntimeError raised by an external demo integration."""


def _make_demo(tmp_path: Path) -> nks_demo.NKSDemo:
    demo = nks_demo.NKSDemo.__new__(nks_demo.NKSDemo)
    demo.temp_dir = str(tmp_path / "nks-demo-temp")
    demo.graph_store = SimpleNamespace(
        get_graph_stats=lambda: {
            "canonical_entities": 0,
            "canonical_relations": 0,
            "candidate_entities": 0,
            "candidate_relations": 0,
        }
    )
    return demo


def test_run_all_demos_propagates_external_runtime_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    demo = _make_demo(tmp_path)
    cleanup_calls: list[tuple[str, bool]] = []

    monkeypatch.setattr(nks_demo, "NKS_AVAILABLE", True)
    monkeypatch.setattr(
        demo,
        "demo_1_extraction",
        lambda: (_ for _ in ()).throw(ExternalDemoRuntimeError("external boom")),
    )
    monkeypatch.setattr(
        "shutil.rmtree", lambda path, ignore_errors: cleanup_calls.append((path, ignore_errors))
    )

    with pytest.raises(ExternalDemoRuntimeError, match="external boom"):
        demo.run_all_demos()

    captured = capsys.readouterr()
    assert "Demo failed with error" not in captured.out
    assert cleanup_calls == [(demo.temp_dir, True)]


def test_run_all_demos_wraps_supported_builtin_runtime_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    demo = _make_demo(tmp_path)
    cleanup_calls: list[tuple[str, bool]] = []

    monkeypatch.setattr(nks_demo, "NKS_AVAILABLE", True)
    monkeypatch.setattr(
        demo,
        "demo_1_extraction",
        lambda: (_ for _ in ()).throw(RuntimeError("builtin boom")),
    )
    monkeypatch.setattr(
        "shutil.rmtree", lambda path, ignore_errors: cleanup_calls.append((path, ignore_errors))
    )

    demo.run_all_demos()

    captured = capsys.readouterr()
    assert "Demo failed with error: builtin boom" in captured.out
    assert cleanup_calls == [(demo.temp_dir, True)]


def test_run_all_demos_wraps_supported_sqlite_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    demo = _make_demo(tmp_path)
    cleanup_calls: list[tuple[str, bool]] = []

    monkeypatch.setattr(nks_demo, "NKS_AVAILABLE", True)
    monkeypatch.setattr(
        demo,
        "demo_1_extraction",
        lambda: (_ for _ in ()).throw(sqlite3.OperationalError("db boom")),
    )
    monkeypatch.setattr(
        "shutil.rmtree", lambda path, ignore_errors: cleanup_calls.append((path, ignore_errors))
    )

    demo.run_all_demos()

    captured = capsys.readouterr()
    assert "Demo failed with error: db boom" in captured.out
    assert cleanup_calls == [(demo.temp_dir, True)]
