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
# Test Harvest Cmd ≡ Test
# 内涵 ≝ {Test, Harvest, Cmd}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHarvestCmd)}
# 功能 ⊢ {Test_Harvest, Harvest_Cmd, Cmd_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

from types import SimpleNamespace

import pytest

from bin.bos_cli import harvest_cmd


class _ValueErrorRegistry:
    def get_source(self, source_id: str) -> None:
        raise ValueError(f"bad source: {source_id}")


class _LookupErrorRegistry:
    def get_source(self, source_id: str) -> None:
        raise LookupError(f"boom: {source_id}")


class _MissingSourceId:
    enabled = True

    @property
    def source_id(self) -> str:
        raise AttributeError("missing source_id")


class _UnexpectedSourceId:
    enabled = True

    @property
    def source_id(self) -> str:
        raise LookupError("unexpected source_id failure")


def test_run_harvest_single_reports_supported_runtime_errors(capsys: pytest.CaptureFixture[str]) -> None:
    harvest_cmd._run_harvest_single("demo", _ValueErrorRegistry(), object())

    assert "收割 demo 失败: bad source: demo" in capsys.readouterr().out


def test_run_harvest_single_propagates_unexpected_errors() -> None:
    with pytest.raises(LookupError, match="boom: demo"):
        harvest_cmd._run_harvest_single("demo", _LookupErrorRegistry(), object())


def test_run_harvest_all_reports_supported_runtime_errors(capsys: pytest.CaptureFixture[str]) -> None:
    registry = SimpleNamespace(sources={"demo": _MissingSourceId()})

    harvest_cmd._run_harvest_all(registry, object())

    output = capsys.readouterr().out
    assert "找到 1 个启用的数据源" in output
    assert "[错误] missing source_id" in output


def test_run_harvest_all_propagates_unexpected_errors() -> None:
    registry = SimpleNamespace(sources={"demo": _UnexpectedSourceId()})

    with pytest.raises(LookupError, match="unexpected source_id failure"):
        harvest_cmd._run_harvest_all(registry, object())
