from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: Focused regressions for load oracle sensing and fallback behavior.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Load Oracle ≡ Test
# 内涵 ≝ {Test, Load, Oracle}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLoadOracle)}
# 功能 ⊢ {Test_Load, Load_Oracle, Oracle_Init}
# =============================================================================



from types import SimpleNamespace

import pytest

import nucleus.Z_Microkernel.engine.load_oracle as load_oracle
from nucleus.Z_Microkernel.engine.load_oracle import LoadOracle


def test_get_current_load_returns_weighted_score(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(load_oracle.psutil, "cpu_percent", lambda interval=0.1: 40.0)
    monkeypatch.setattr(
        load_oracle.psutil,
        "virtual_memory",
        lambda: SimpleNamespace(percent=20.0),
    )

    assert LoadOracle.get_current_load() == 0.34


def test_get_current_load_returns_default_on_oserror(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _boom(*_args: object, **_kwargs: object) -> float:
        raise OSError("sensor offline")

    monkeypatch.setattr(load_oracle.psutil, "cpu_percent", _boom)

    assert LoadOracle.get_current_load() == 0.5


def test_get_current_load_bubbles_unexpected_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def _boom(*_args: object, **_kwargs: object) -> float:
        raise RuntimeError("boom")

    monkeypatch.setattr(load_oracle.psutil, "cpu_percent", _boom)

    with pytest.raises(RuntimeError, match="boom"):
        LoadOracle.get_current_load()
