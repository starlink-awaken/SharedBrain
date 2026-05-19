from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Regression coverage for dashboard_v2 sparkline error handling.
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dashboard V2 Cli ≡ Test
# 内涵 ≝ {Test, Dashboard, V2, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboardV2Cli)}
# 功能 ⊢ {Test_Dashboard, Dashboard_V2, V2_Init}
# =============================================================================



import pytest

from bin.bos_cli import dashboard_v2


class _ValueErrorSparkline:
    def __init__(self, *_args, **_kwargs) -> None:
        msg = "bad sparkline input"
        raise ValueError(msg)


class _RuntimeErrorSparkline:
    def __init__(self, *_args, **_kwargs) -> None:
        msg = "unexpected sparkline failure"
        raise RuntimeError(msg)


def test_panel_economy_ignores_expected_sparkline_input_errors(monkeypatch) -> None:
    dashboard = dashboard_v2.DashboardV2()
    dashboard._eu_history = [10.0]
    monkeypatch.setattr(dashboard_v2, "_HAS_SPARKLINE", True)
    monkeypatch.setattr(dashboard_v2, "Sparkline", _ValueErrorSparkline)

    panel = dashboard._panel_economy({"balance": 12.5, "nectar_price": 1.1})

    assert panel.title == "[bold yellow]ECONOMY[/]"


def test_panel_economy_propagates_unexpected_sparkline_errors(monkeypatch) -> None:
    dashboard = dashboard_v2.DashboardV2()
    dashboard._eu_history = [10.0]
    monkeypatch.setattr(dashboard_v2, "_HAS_SPARKLINE", True)
    monkeypatch.setattr(dashboard_v2, "Sparkline", _RuntimeErrorSparkline)

    with pytest.raises(RuntimeError, match="unexpected sparkline failure"):
        dashboard._panel_economy({"balance": 12.5, "nectar_price": 1.1})


def test_panel_economy_history_ignores_expected_sparkline_input_errors(monkeypatch) -> None:
    dashboard = dashboard_v2.DashboardV2()
    dashboard._eu_history = [1.0, 2.0, 3.0]
    monkeypatch.setattr(dashboard_v2, "Sparkline", _ValueErrorSparkline)

    panel = dashboard._panel_economy_history()

    assert panel.title == "[bold yellow]EU HISTORY[/]"


def test_panel_economy_history_propagates_unexpected_sparkline_errors(monkeypatch) -> None:
    dashboard = dashboard_v2.DashboardV2()
    dashboard._eu_history = [1.0, 2.0, 3.0]
    monkeypatch.setattr(dashboard_v2, "Sparkline", _RuntimeErrorSparkline)

    with pytest.raises(RuntimeError, match="unexpected sparkline failure"):
        dashboard._panel_economy_history()
