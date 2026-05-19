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
# Test Economy Import Fail Fast ≡ Test
# 内涵 ≝ {Test, Economy, Import, Fail, Fast}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEconomyImportFailFast)}
# 功能 ⊢ {Test_Economy, Economy_Import, Import_Init}
# =============================================================================

# ---
# domain: D-Economy
# layer: test
# status: active
# ---

import sys
from pathlib import Path

import pytest

from tests.unit.bootstrap import load_module_from_path


def _assert_module_fails_fast(
    monkeypatch: pytest.MonkeyPatch,
    *,
    module_name: str,
    relative_path: str,
    expected_message: str,
) -> None:
    module_path = Path(__file__).parents[4] / relative_path
    original_import = __import__

    def _failing_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("synthetic missing BaseMembrane")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.delitem(sys.modules, module_name, raising=False)
    monkeypatch.setattr("builtins.__import__", _failing_import)

    with pytest.raises(RuntimeError, match=expected_message):
        load_module_from_path(module_name, module_path)


def test_eu_visualizer_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Economy.organs.eu_visualizer",
        relative_path="organs/D_Economy/organs/eu_visualizer.py",
        expected_message="EUVisualizer requires BaseMembrane",
    )


def test_metabolism_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Economy.organs.metabolism",
        relative_path="organs/D_Economy/organs/metabolism.py",
        expected_message="MetabolicMonitor requires BaseMembrane",
    )


def test_economy_controller_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Economy.organs.economy_controller",
        relative_path="organs/D_Economy/organs/economy_controller.py",
        expected_message="EconomyController requires BaseMembrane",
    )
