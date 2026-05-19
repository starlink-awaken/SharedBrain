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
# Test Meta Protocol Test Basic Runner ≡ Test
# 内涵 ≝ {Test, Meta, Protocol, Test, Basic, Runner}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetaProtocolTestBasicRunner)}
# 功能 ⊢ {Test_Meta, Meta_Protocol, Protocol_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import subprocess
import sys
from pathlib import Path

import pytest

import nucleus.Z_Microkernel.organs.meta_protocol.test_basic as test_basic_mod

PROJECT_ROOT = Path(__file__).resolve().parents[6]


def _patch_all_success(monkeypatch) -> None:
    monkeypatch.setattr(test_basic_mod, "test_imports", lambda: None)
    monkeypatch.setattr(test_basic_mod, "test_service_singleton", lambda: None)
    monkeypatch.setattr(test_basic_mod, "test_operations", lambda: None)
    monkeypatch.setattr(test_basic_mod, "test_worker", lambda: None)
    monkeypatch.setattr(test_basic_mod, "test_boundary_protocols", lambda: None)


def test_main_returns_zero_when_all_checks_succeed(monkeypatch, capsys) -> None:
    _patch_all_success(monkeypatch)

    assert test_basic_mod.main() == 0

    captured = capsys.readouterr()
    assert "Total: 5/5 tests passed" in captured.out


def test_main_returns_one_for_supported_assertion_failures(monkeypatch, capsys) -> None:
    _patch_all_success(monkeypatch)
    monkeypatch.setattr(
        test_basic_mod,
        "test_imports",
        lambda: (_ for _ in ()).throw(AssertionError("imports boom")),
    )

    assert test_basic_mod.main() == 1

    captured = capsys.readouterr()
    assert "Imports failed: imports boom" in captured.out


@pytest.mark.xfail(reason="meta_protocol runner requires live BOS daemon services")
def test_module_runner_exits_zero() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "nucleus.Z_Microkernel.organs.meta_protocol.test_basic"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Meta-Protocol Engine - Basic Verification" in result.stdout
