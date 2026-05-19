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
# Test Sla Calculator ≡ Test
# 内涵 ≝ {Test, Sla, Calculator}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestSlaCalculator)}
# 功能 ⊢ {Test_Sla, Sla_Calculator, Calculator_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 0.0.0
Layer: L3
Domain: D-Monitoring
Summary: 'Unit tests for SLACalculator — P15'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---

Unit tests for SLACalculator.

Covers:
  - Basic recording
  - Availability calculation
  - 99.5% threshold semantics
  - Breach detection
  - Alert callbacks
  - History retrieval
  - DB persistence across instances
  - Edge cases: empty, single event, all failures
  - Concurrent writes
"""


import sqlite3
import threading
import time
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def calc(tmp_path: Path):
    """Fresh SLACalculator with isolated SQLite DB."""
    from organs.D_Monitoring.organs.sla_calculator import SLACalculator

    return SLACalculator(db_path=str(tmp_path / "sla.db"))


@pytest.fixture()
def calc_class():
    from organs.D_Monitoring.organs.sla_calculator import SLACalculator

    return SLACalculator


# ===========================================================================
# 1. Class-level constants
# ===========================================================================


class TestConstants:
    def test_target_sla_is_995(self, calc_class):
        assert calc_class.TARGET_SLA == 0.995

    def test_target_sla_is_float(self, calc_class):
        assert isinstance(calc_class.TARGET_SLA, float)

    def test_instance_inherits_target(self, calc):
        assert calc.TARGET_SLA == 0.995


# ===========================================================================
# 2. record_event — basic persistence
# ===========================================================================


class TestRecordEvent:
    def test_record_success_event(self, calc):
        calc.record_event("svc-a", success=True)
        # No exception = pass

    def test_record_failure_event(self, calc):
        calc.record_event("svc-a", success=False)

    def test_record_with_latency(self, calc):
        calc.record_event("svc-a", success=True, latency_ms=123.4)
        history = calc.get_history("svc-a")
        assert history[0]["latency_ms"] == pytest.approx(123.4)

    def test_record_multiple_services(self, calc):
        calc.record_event("svc-a", success=True)
        calc.record_event("svc-b", success=True)
        services = calc.get_all_services()
        assert "svc-a" in services
        assert "svc-b" in services

    def test_record_zero_latency_default(self, calc):
        calc.record_event("svc-a", success=True)
        h = calc.get_history("svc-a")
        assert h[0]["latency_ms"] == 0.0


# ===========================================================================
# 3. get_availability
# ===========================================================================


class TestGetAvailability:
    def test_empty_service_returns_one(self, calc):
        assert calc.get_availability("nonexistent") == 1.0

    def test_single_success_returns_one(self, calc):
        calc.record_event("svc", success=True)
        assert calc.get_availability("svc") == pytest.approx(1.0)

    def test_single_failure_returns_zero(self, calc):
        calc.record_event("svc", success=False)
        assert calc.get_availability("svc") == pytest.approx(0.0)

    def test_half_and_half(self, calc):
        for _ in range(5):
            calc.record_event("svc", success=True)
        for _ in range(5):
            calc.record_event("svc", success=False)
        assert calc.get_availability("svc") == pytest.approx(0.5)

    def test_99_5_percent_exact(self, calc):
        for _ in range(995):
            calc.record_event("svc", success=True)
        for _ in range(5):
            calc.record_event("svc", success=False)
        avail = calc.get_availability("svc")
        assert avail == pytest.approx(0.995, abs=1e-6)

    def test_window_hours_override(self, calc):
        """Events older than the requested window should be excluded."""
        # Record now
        calc.record_event("svc", success=True)
        # A tiny window (nearly 0 hours) should exclude everything
        # → returns 1.0 (no data)
        avail = calc.get_availability("svc", window_hours=0)
        assert avail == pytest.approx(1.0)

    def test_all_successes(self, calc):
        for _ in range(100):
            calc.record_event("svc", success=True)
        assert calc.get_availability("svc") == pytest.approx(1.0)

    def test_all_failures(self, calc):
        for _ in range(100):
            calc.record_event("svc", success=False)
        assert calc.get_availability("svc") == pytest.approx(0.0)


# ===========================================================================
# 4. 99.5% threshold / breach detection
# ===========================================================================


class TestBreachDetection:
    def test_exactly_at_target_not_breaching(self, calc):
        for _ in range(995):
            calc.record_event("svc", success=True)
        for _ in range(5):
            calc.record_event("svc", success=False)
        status = calc.get_sla_status("svc")
        assert not status["breaching"]

    def test_below_target_is_breaching(self, calc):
        for _ in range(990):
            calc.record_event("svc", success=True)
        for _ in range(10):
            calc.record_event("svc", success=False)
        status = calc.get_sla_status("svc")
        assert status["breaching"]

    def test_above_target_not_breaching(self, calc):
        for _ in range(999):
            calc.record_event("svc", success=True)
        for _ in range(1):
            calc.record_event("svc", success=False)
        status = calc.get_sla_status("svc")
        assert not status["breaching"]

    def test_breach_report_empty_when_no_breach(self, calc):
        for _ in range(100):
            calc.record_event("svc", success=True)
        assert calc.get_breach_report() == []

    def test_breach_report_contains_breaching_service(self, calc):
        for _ in range(9):
            calc.record_event("svc", success=True)
        for _ in range(1):
            calc.record_event("svc", success=False)  # 90% → breach
        report = calc.get_breach_report()
        assert len(report) == 1
        assert report[0]["service"] == "svc"
        assert report[0]["breaching"] is True


class TestConnectionLifecycle:
    def test_sqlite_connections_are_closed(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
        from organs.D_Monitoring.organs.sla_calculator import SLACalculator

        original_connect = sqlite3.connect
        created: list[sqlite3.Connection] = []
        closed: list[sqlite3.Connection] = []

        class TrackingConnection(sqlite3.Connection):
            def close(self) -> None:
                closed.append(self)
                return super().close()

        def tracking_connect(*args, **kwargs):
            kwargs.setdefault("factory", TrackingConnection)
            conn = original_connect(*args, **kwargs)
            created.append(conn)
            return conn

        monkeypatch.setattr(sqlite3, "connect", tracking_connect)

        calc = SLACalculator(db_path=str(tmp_path / "sla.db"))
        calc.record_event("svc", success=True)
        calc.get_sla_status("svc")
        calc.get_history("svc")

        assert created, "expected tracked sqlite connections to be created"
        assert len(closed) == len(created)


# ===========================================================================
# 5. get_sla_status — returned dict shape
# ===========================================================================


class TestGetSlaStatus:
    def test_keys_present(self, calc):
        calc.record_event("svc", success=True)
        status = calc.get_sla_status("svc")
        for key in ("service", "availability", "target", "breaching", "total_events", "failures"):
            assert key in status

    def test_target_is_995(self, calc):
        calc.record_event("svc", success=True)
        assert calc.get_sla_status("svc")["target"] == pytest.approx(0.995)

    def test_total_events_counted(self, calc):
        for _ in range(7):
            calc.record_event("svc", success=True)
        assert calc.get_sla_status("svc")["total_events"] == 7

    def test_failures_counted(self, calc):
        calc.record_event("svc", success=True)
        calc.record_event("svc", success=False)
        calc.record_event("svc", success=False)
        status = calc.get_sla_status("svc")
        assert status["failures"] == 2

    def test_empty_service_not_breaching(self, calc):
        status = calc.get_sla_status("brand-new-svc")
        assert not status["breaching"]
        assert status["availability"] == pytest.approx(1.0)


# ===========================================================================
# 6. Alert callbacks
# ===========================================================================


class TestAlertCallbacks:
    def test_callback_fires_on_breach(self, calc):
        alerts: list[tuple] = []
        calc.register_alert_callback(lambda svc, avail, target: alerts.append((svc, avail, target)))

        # 90% availability → breach
        for _ in range(9):
            calc.record_event("svc", success=True)
        calc.record_event("svc", success=False)

        assert len(alerts) >= 1
        assert alerts[-1][0] == "svc"

    def test_callback_receives_correct_availability(self, calc):
        received: list[float] = []
        calc.register_alert_callback(lambda svc, avail, target: received.append(avail))

        for _ in range(9):
            calc.record_event("svc", success=True)
        calc.record_event("svc", success=False)  # 90%

        assert len(received) >= 1
        assert received[-1] == pytest.approx(0.9)

    def test_callback_not_fired_when_healthy(self, calc):
        alerts: list = []
        calc.register_alert_callback(lambda *_: alerts.append(True))

        for _ in range(100):
            calc.record_event("svc", success=True)

        assert len(alerts) == 0

    def test_multiple_callbacks_all_fire(self, calc):
        a, b = [], []
        calc.register_alert_callback(lambda *_: a.append(1))
        calc.register_alert_callback(lambda *_: b.append(1))

        for _ in range(9):
            calc.record_event("svc", success=True)
        calc.record_event("svc", success=False)

        assert len(a) >= 1
        assert len(b) >= 1

    def test_crashing_callback_does_not_propagate(self, calc):
        def bad_cb(*_):
            raise RuntimeError("boom")

        calc.register_alert_callback(bad_cb)

        # Should not raise
        for _ in range(9):
            calc.record_event("svc", success=True)
        calc.record_event("svc", success=False)  # triggers bad_cb


# ===========================================================================
# 7. History
# ===========================================================================


class TestHistory:
    def test_history_empty_for_unknown_service(self, calc):
        assert calc.get_history("unknown") == []

    def test_history_returns_recorded_events(self, calc):
        calc.record_event("svc", success=True, latency_ms=10.0)
        calc.record_event("svc", success=False, latency_ms=20.0)
        h = calc.get_history("svc")
        assert len(h) == 2

    def test_history_ordered_newest_first(self, calc):
        calc.record_event("svc", success=True, latency_ms=1.0)
        time.sleep(0.01)
        calc.record_event("svc", success=True, latency_ms=2.0)
        h = calc.get_history("svc")
        assert h[0]["latency_ms"] == pytest.approx(2.0)

    def test_history_limit_respected(self, calc):
        for _ in range(20):
            calc.record_event("svc", success=True)
        h = calc.get_history("svc", limit=5)
        assert len(h) == 5

    def test_history_event_shape(self, calc):
        calc.record_event("svc", success=True, latency_ms=55.5)
        h = calc.get_history("svc")
        event = h[0]
        assert "id" in event
        assert "service" in event
        assert "success" in event
        assert "latency_ms" in event
        assert "recorded_at" in event

    def test_history_success_boolean(self, calc):
        calc.record_event("svc", success=True)
        calc.record_event("svc", success=False)
        h = calc.get_history("svc")
        successes = {e["success"] for e in h}
        assert True in successes
        assert False in successes


# ===========================================================================
# 8. Persistence — data survives between instances
# ===========================================================================


class TestPersistence:
    def test_events_survive_reinitialisation(self, tmp_path: Path):
        from organs.D_Monitoring.organs.sla_calculator import SLACalculator

        db = str(tmp_path / "persist.db")
        c1 = SLACalculator(db_path=db)
        for _ in range(100):
            c1.record_event("svc", success=True)

        c2 = SLACalculator(db_path=db)
        assert c2.get_sla_status("svc")["total_events"] == 100

    def test_availability_correct_after_reload(self, tmp_path: Path):
        from organs.D_Monitoring.organs.sla_calculator import SLACalculator

        db = str(tmp_path / "persist2.db")
        c1 = SLACalculator(db_path=db)
        for _ in range(99):
            c1.record_event("svc", success=True)
        c1.record_event("svc", success=False)

        c2 = SLACalculator(db_path=db)
        assert c2.get_availability("svc") == pytest.approx(0.99)


# ===========================================================================
# 9. Concurrent writes
# ===========================================================================


class TestConcurrentWrites:
    def test_concurrent_record_events(self, calc):
        errors: list[Exception] = []

        def worker(idx: int):
            try:
                for _ in range(50):
                    calc.record_event(f"svc-{idx % 3}", success=True)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == [], f"Concurrent errors: {errors}"
        # We have 6 threads × 50 = 300 events spread over 3 services
        total = sum(calc.get_sla_status(f"svc-{i}")["total_events"] for i in range(3))
        assert total == 300
