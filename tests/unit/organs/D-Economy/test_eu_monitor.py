"""
---
Type: Tests
Status: Active
Layer: L5-Economy
Summary: Unit tests for EUMonitor — threshold detection, callbacks, start/stop.
---
"""

import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))

import pytest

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
        from eu_monitor import EUMonitor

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
        from eu_monitor import EUMonitor

        ledger = _FakeLedger({"@Rich": 50_000.0})
        m = EUMonitor(ledger)
        alerts = m.check_now()
        assert alerts == []

    # -- 3. alert fires when balance is below threshold -----------------------

    def test_alert_fires_for_low_balance(self):
        """An EUAlert is created when an agent balance falls below threshold."""
        from eu_monitor import EUAlert, EUMonitor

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
        from eu_monitor import EUAlert, EUMonitor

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
        from eu_monitor import EUMonitor

        ledger = _FakeLedger(
            {"@Rich": 10_000.0, "@Mid": 101.0, "@Poor": 50.0, "@Empty": 0.0}
        )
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
        from eu_monitor import EUMonitor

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
        from eu_monitor import EUMonitor

        ledger = _NoGetAllLedger(balance=50.0)
        m = EUMonitor(ledger)
        alerts = m.check_now()

        assert len(alerts) == 1
        assert alerts[0].agent_id == "@System"

    # -- 8. callback exception is swallowed cleanly ---------------------------

    def test_bad_callback_does_not_crash(self):
        """An exception in a callback is swallowed; other callbacks still run."""
        from eu_monitor import EUMonitor

        ledger = _FakeLedger({"@Agent": 1.0})
        m = EUMonitor(ledger)

        results: list[str] = []
        m.register_alert_callback(lambda _: (_ for _ in ()).throw(RuntimeError("boom")))
        m.register_alert_callback(lambda _: results.append("ok"))

        m.check_now()
        assert results == ["ok"]
