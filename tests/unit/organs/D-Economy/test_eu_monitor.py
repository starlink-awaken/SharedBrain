"""
---
Type: Tests
Status: Active
Layer: L5-Economy
Summary: Unit tests for EUMonitor — threshold detection, callbacks, start/stop.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

import importlib.util
import sys

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Eu Monitor ≡ Test
# 内涵 ≝ {Test, Eu, Monitor}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEuMonitor)}
# 功能 ⊢ {Test_Eu, Eu_Monitor, Monitor_Init}
# =============================================================================
import time
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Economy.organs.eu_monitor import EUAlert, EUMonitor

# ---------------------------------------------------------------------------
# Helpers / fakes
# ---------------------------------------------------------------------------


class _FakeLedger:
    """Minimal ledger stub with configurable per-agent balances."""

    def __init__(self, balances: dict | None = None):
        self._balances: dict[str, float] = balances or {}

    def get_all_balances(self) -> dict[str, float]:
        return dict(self._balances)

    def set_balance(self, agent_id: str, balance: float) -> None:
        self._balances[agent_id] = balance

    def get_balance(self) -> float:
        return sum(self._balances.values())


class _NoGetAllLedger:
    """Ledger that only exposes get_balance (fallback path)."""

    def __init__(self, balance: float):
        self._balance = balance

    def get_balance(self) -> float:
        return self._balance


# ---------------------------------------------------------------------------
# Test class
# ---------------------------------------------------------------------------


class TestEUMonitor:
    """EUMonitor unit test suite — 6 core scenarios."""

    @pytest.fixture
    def monitor(self):
        ledger = _FakeLedger({"@AgentA": 500.0, "@AgentB": 200.0})
        m = EUMonitor(ledger)
        # Use a very short interval so background tests finish quickly
        m.CHECK_INTERVAL = 0.05
        return m

    # -- 1. start / stop -------------------------------------------------------

    def test_start_and_stop(self, monitor):
        """Monitor thread starts and stops cleanly."""
        monitor.start()
        assert monitor._running is True
        assert monitor._thread is not None
        assert monitor._thread.is_alive()

        monitor.stop()
        # Give the thread time to notice _running=False
        time.sleep(0.15)
        assert monitor._running is False

    # -- 2. no alert when balance is above threshold --------------------------

    def test_no_alert_above_threshold(self):
        """No alerts fired when all balances are well above the threshold."""
        ledger = _FakeLedger({"@Rich": 50_000.0})
        m = EUMonitor(ledger)
        alerts = m.check_now()
        assert alerts == []

    # -- 3. alert fires when balance is below threshold -----------------------

    def test_alert_fires_for_low_balance(self):
        """An EUAlert is created when an agent balance falls below threshold."""
        ledger = _FakeLedger({"@PoorAgent": 10.0})
        m = EUMonitor(ledger)
        alerts = m.check_now()

        assert len(alerts) == 1
        alert = alerts[0]
        assert isinstance(alert, EUAlert)
        assert alert.agent_id == "@PoorAgent"
        assert alert.alert_type == "low_balance"
        assert alert.current_balance == 10.0
        assert alert.threshold == m.LOW_BALANCE_THRESHOLD

    # -- 4. callback is invoked when alert fires ------------------------------

    def test_callback_invoked_on_alert(self):
        """Registered callbacks receive the EUAlert when one fires."""
        fired: list[EUAlert] = []

        ledger = _FakeLedger({"@Agent": 5.0})
        m = EUMonitor(ledger)
        m.register_alert_callback(fired.append)
        m.check_now()

        assert len(fired) == 1
        assert fired[0].agent_id == "@Agent"

    # -- 5. multiple agents — only low-balance agents trigger alerts ----------

    def test_only_low_balance_agents_alert(self):
        """Only agents below threshold generate alerts; others are silent."""
        ledger = _FakeLedger({"@Rich": 10_000.0, "@Mid": 101.0, "@Poor": 50.0, "@Empty": 0.0})
        m = EUMonitor(ledger)
        alerts = m.check_now()

        alerted_ids = {a.agent_id for a in alerts}
        assert "@Rich" not in alerted_ids
        assert "@Mid" not in alerted_ids
        assert "@Poor" in alerted_ids
        assert "@Empty" in alerted_ids

    # -- 6. get_recent_alerts returns a capped slice --------------------------

    def test_get_recent_alerts_limit(self):
        """get_recent_alerts(limit=N) returns at most N entries."""
        # Create 5 poor agents
        balances = {f"@Agent{i}": float(i) for i in range(5)}
        ledger = _FakeLedger(balances)
        m = EUMonitor(ledger)
        m.check_now()  # all 5 fire

        assert len(m.get_recent_alerts(limit=3)) == 3
        assert len(m.get_recent_alerts(limit=10)) == 5

    # -- 7. fallback when ledger has no get_all_balances ----------------------

    def test_fallback_to_get_balance(self):
        """Monitor falls back to get_balance() when get_all_balances is absent."""
        ledger = _NoGetAllLedger(balance=50.0)
        m = EUMonitor(ledger)
        alerts = m.check_now()

        assert len(alerts) == 1
        assert alerts[0].agent_id == "@System"

    # -- 8. callback exception is swallowed cleanly ---------------------------

    def test_bad_callback_does_not_crash(self):
        """An exception in a callback is swallowed; other callbacks still run."""
        ledger = _FakeLedger({"@Agent": 1.0})
        m = EUMonitor(ledger)

        results: list[str] = []
        m.register_alert_callback(lambda _: (_ for _ in ()).throw(RuntimeError("boom")))
        m.register_alert_callback(lambda _: results.append("ok"))

        m.check_now()
        assert results == ["ok"]


# ===========================================================================
# Extended coverage — metabolic_degradation, multi-callback, stop()
# ===========================================================================


class TestEUMonitorExtended:
    """Extended EUMonitor tests: metabolic degradation, multi-callback, stop."""

    # -- metabolic_degradation alert ------------------------------------------

    def test_metabolic_degradation_alert_fires_on_low_balance(self):
        """When balance < threshold, alert_type indicates the problem."""
        ledger = _FakeLedger({"@Degraded": 10.0})
        m = EUMonitor(ledger)
        alerts = m.check_now()

        assert len(alerts) == 1
        assert alerts[0].agent_id == "@Degraded"
        assert alerts[0].current_balance == 10.0
        assert alerts[0].threshold == EUMonitor.LOW_BALANCE_THRESHOLD

    def test_no_alert_above_threshold(self):
        """Balance above threshold must not fire any alerts."""
        ledger = _FakeLedger({"@Healthy": 99999.0})
        m = EUMonitor(ledger)
        alerts = m.check_now()
        assert alerts == []

    def test_exactly_at_threshold_no_alert(self):
        """Balance equal to threshold is NOT below threshold; no alert fired."""
        ledger = _FakeLedger({"@Edge": EUMonitor.LOW_BALANCE_THRESHOLD})
        m = EUMonitor(ledger)
        alerts = m.check_now()
        assert alerts == []

    # -- multiple callbacks all receive the same alert ------------------------

    def test_multiple_callbacks_all_receive_alert(self):
        """Every registered callback is invoked with the same EUAlert instance."""
        ledger = _FakeLedger({"@Poor": 5.0})
        m = EUMonitor(ledger)

        received_a: list[EUAlert] = []
        received_b: list[EUAlert] = []
        received_c: list[EUAlert] = []

        m.register_alert_callback(received_a.append)
        m.register_alert_callback(received_b.append)
        m.register_alert_callback(received_c.append)

        m.check_now()

        assert len(received_a) == 1
        assert len(received_b) == 1
        assert len(received_c) == 1
        # All three should have received the same alert data
        assert received_a[0].agent_id == received_b[0].agent_id == received_c[0].agent_id

    def test_callback_exception_does_not_break_subsequent_callbacks(self):
        """A raising callback is silenced; other callbacks still execute."""
        ledger = _FakeLedger({"@X": 0.0})
        m = EUMonitor(ledger)

        results: list[str] = []

        def _bad(_alert):
            raise ValueError("intentional failure")

        m.register_alert_callback(_bad)
        m.register_alert_callback(lambda _: results.append("second"))
        m.register_alert_callback(lambda _: results.append("third"))

        m.check_now()

        assert "second" in results
        assert "third" in results

    # -- stop() terminates the background thread ------------------------------

    def test_stop_terminates_daemon_thread(self):
        """stop() sets _running=False; the daemon thread exits after the next sleep."""
        # Use a very short interval to keep the test fast
        ledger = _FakeLedger({"@Ok": 99999.0})
        m = EUMonitor(ledger)
        original_interval = EUMonitor.CHECK_INTERVAL
        EUMonitor.CHECK_INTERVAL = 0.05  # 50ms for testing

        try:
            m.start()
            assert m._thread is not None
            assert m._thread.is_alive()

            m.stop()
            assert m._running is False

            # Thread should die within a reasonable time after stop
            m._thread.join(timeout=2.0)
            assert not m._thread.is_alive(), "Thread should have exited after stop()"
        finally:
            EUMonitor.CHECK_INTERVAL = original_interval

    def test_stop_before_start_is_safe(self):
        """stop() called before start() should not raise."""
        ledger = _FakeLedger()
        m = EUMonitor(ledger)
        m.stop()  # should not raise
        assert m._running is False


def test_eu_monitor_import_fails_fast_when_base_membrane_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Import must fail loudly instead of degrading to object when BaseMembrane is missing."""
    module_name = "organs.D_Economy.organs.eu_monitor"
    module_path = Path(__file__).parents[4] / "organs" / "D_Economy" / "organs" / "eu_monitor.py"

    original_import = __import__

    def _failing_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("synthetic missing BaseMembrane")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.delitem(sys.modules, module_name, raising=False)
    monkeypatch.setattr("builtins.__import__", _failing_import)

    spec = importlib.util.spec_from_file_location(module_name, module_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)

    with pytest.raises(RuntimeError, match="EUMonitor requires BaseMembrane"):
        spec.loader.exec_module(module)  # type: ignore[union-attr]
