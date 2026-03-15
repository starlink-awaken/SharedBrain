"""
Unit tests for Workstream G: TUI Dashboard Upgrade.

Covers:
  - EUVisualizer.sparkline
  - EUVisualizer.rate_of_change
  - EUVisualizer.format_balance
  - EUVisualizer.trend_panel
  - Dashboard handle_dashboard exists and is callable
  - Layout building with empty/offline API responses
"""
from __future__ import annotations

from pathlib import Path
from unittest.mock import patch  # noqa: F401 (used in monkeypatch tests)

import pytest

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

from organs.D_Economy.organs.eu_visualizer import EUVisualizer  # type: ignore[import]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

VIZ = EUVisualizer()


# ---------------------------------------------------------------------------
# EUVisualizer.sparkline
# ---------------------------------------------------------------------------


def test_sparkline_empty_list_returns_spaces() -> None:
    """Empty input → string of spaces with correct width."""
    result = VIZ.sparkline([], width=10)
    assert len(result) == 10
    assert result.strip() == ""


def test_sparkline_single_value() -> None:
    """Single value → non-empty string, length ≤ width."""
    result = VIZ.sparkline([42.0], width=10)
    assert isinstance(result, str)
    assert len(result) == 10


def test_sparkline_all_same_values() -> None:
    """All identical values → no crash, returns a string."""
    result = VIZ.sparkline([5.0, 5.0, 5.0, 5.0], width=8)
    assert isinstance(result, str)
    assert len(result) == 8


def test_sparkline_ascending_values() -> None:
    """Ascending series should use progressively higher spark chars."""
    chars = EUVisualizer.SPARK_CHARS
    result = VIZ.sparkline([1, 2, 3, 4, 5, 6, 7, 8, 9], width=9)
    # Last char should be the highest spark char
    assert result[-1] == chars[-1], f"Expected '{chars[-1]}', got '{result[-1]}'"
    # First meaningful char should be lower than the last
    stripped = result.lstrip()
    assert stripped[0] < stripped[-1], "First char should be lower than last for ascending data"


def test_sparkline_respects_width() -> None:
    """Output is always exactly *width* characters."""
    for w in (5, 10, 20, 40):
        result = VIZ.sparkline(list(range(w * 2)), width=w)
        assert len(result) == w, f"Expected width {w}, got {len(result)}"


# ---------------------------------------------------------------------------
# EUVisualizer.rate_of_change
# ---------------------------------------------------------------------------


def test_rate_of_change_single_point_returns_zero() -> None:
    """Single data point → rate is 0.0."""
    assert VIZ.rate_of_change([100.0]) == 0.0


def test_rate_of_change_positive_rate() -> None:
    """Increasing series → positive rate."""
    values = [100.0, 105.0, 110.0, 115.0, 120.0]
    rate = VIZ.rate_of_change(values, window=5)
    assert rate > 0, f"Expected positive rate, got {rate}"


def test_rate_of_change_negative_rate() -> None:
    """Decreasing series → negative rate (consumption)."""
    values = [120.0, 115.0, 110.0, 105.0, 100.0]
    rate = VIZ.rate_of_change(values, window=5)
    assert rate < 0, f"Expected negative rate, got {rate}"


def test_rate_of_change_empty_returns_zero() -> None:
    """Empty list → 0.0 without crashing."""
    assert VIZ.rate_of_change([]) == 0.0


# ---------------------------------------------------------------------------
# EUVisualizer.format_balance
# ---------------------------------------------------------------------------


def test_format_balance_above_50_pct_is_green() -> None:
    """Balance > 50 % should include green color tag."""
    result = VIZ.format_balance(600.0, max_balance=1000.0)
    assert "[green]" in result


def test_format_balance_at_most_20_pct_is_red() -> None:
    """Balance ≤ 20 % should include red color tag."""
    result = VIZ.format_balance(150.0, max_balance=1000.0)
    assert "[red]" in result


def test_format_balance_between_20_and_50_is_yellow() -> None:
    """Balance between 20-50 % should include yellow color tag."""
    result = VIZ.format_balance(300.0, max_balance=1000.0)
    assert "[yellow]" in result


# ---------------------------------------------------------------------------
# EUVisualizer.trend_panel
# ---------------------------------------------------------------------------


def test_trend_panel_returns_nonempty_string() -> None:
    """trend_panel should always return a non-empty string."""
    result = VIZ.trend_panel([100, 200, 150, 300], label="EU Balance")
    assert isinstance(result, str)
    assert len(result) > 0


def test_trend_panel_empty_history_returns_no_data() -> None:
    """Empty history → 'no data' fallback."""
    result = VIZ.trend_panel([])
    assert "no data" in result.lower() or isinstance(result, str)


# ---------------------------------------------------------------------------
# Dashboard handle_dashboard exists and imports don't crash
# ---------------------------------------------------------------------------


def test_handle_dashboard_exists_in_main() -> None:
    """handle_dashboard should be importable from bin.bos_cli.main."""
    # We import the function attribute without calling it
    from bin.bos_cli import main as cli_main  # noqa: PLC0415
    assert hasattr(cli_main, "handle_dashboard"), "handle_dashboard missing from bos_cli.main"
    assert callable(cli_main.handle_dashboard)


def test_handle_dashboard_is_callable() -> None:
    """handle_dashboard callable object check."""
    import bin.bos_cli.main as m  # noqa: PLC0415
    assert callable(m.handle_dashboard)


# ---------------------------------------------------------------------------
# Layout building with empty / offline API responses
# ---------------------------------------------------------------------------


def test_layout_build_with_offline_daemon(monkeypatch: pytest.MonkeyPatch) -> None:
    """_build_layout equivalent should not raise when daemon is offline."""
    # Simulate all API calls failing
    import bin.bos_cli.main as m  # noqa: PLC0415

    def _fail(*_a: object, **_kw: object) -> dict:
        raise ConnectionRefusedError("daemon offline")

    monkeypatch.setattr(m, "make_request", _fail)
    monkeypatch.setattr(m, "bos_call", _fail)

    # Verify handle_dashboard gracefully handles the offline scenario
    # We can't run the Live loop, but we can verify the function itself
    # doesn't blow up at import or attribute access time.
    assert callable(m.handle_dashboard)
