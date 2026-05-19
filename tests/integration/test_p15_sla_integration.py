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
# Test P15 Sla Integration ≡ Test
# 内涵 ≝ {Test, P15, Sla, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP15SlaIntegration)}
# 功能 ⊢ {Test_P15, P15_Sla, Sla_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 0.0.0
Layer: L3
Domain: D-Monitoring
Summary: 'Integration tests for P15 SLA calculator with SLORecorder'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---

P15 integration tests — SLACalculator + SLORecorder.

Covers:
  - SLACalculator + SLORecorder working in tandem
  - Multi-service tracking
  - Breach alert firing end-to-end
  - History + status consistency
  - Mixed-service breach reports
"""


from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def sla(tmp_path: Path):
    from organs.D_Monitoring.organs.sla_calculator import SLACalculator

    return SLACalculator(db_path=str(tmp_path / "sla.db"))


@pytest.fixture()
def slo(tmp_path: Path):
    from organs.D_Monitoring.organs.slo_recorder import SLORecorder

    return SLORecorder(db_path=str(tmp_path / "slo.db"))


@pytest.fixture()
def both(tmp_path: Path):
    from organs.D_Monitoring.organs.sla_calculator import SLACalculator
    from organs.D_Monitoring.organs.slo_recorder import SLORecorder

    sla = SLACalculator(db_path=str(tmp_path / "sla.db"))
    slo = SLORecorder(db_path=str(tmp_path / "slo.db"))
    return sla, slo


# ===========================================================================
# 1. SLACalculator basic integration (self-contained)
# ===========================================================================


class TestSLACalculatorIntegration:
    def test_fresh_calculator_has_no_services(self, sla):
        assert sla.get_all_services() == []

    def test_single_service_recorded_and_retrieved(self, sla):
        sla.record_event("payment-service", success=True, latency_ms=80.0)
        assert "payment-service" in sla.get_all_services()

    def test_availability_100_all_healthy(self, sla):
        for _ in range(200):
            sla.record_event("auth-service", success=True)
        assert sla.get_availability("auth-service") == pytest.approx(1.0)

    def test_breach_report_multi_service(self, sla):
        # svc-a: healthy (99.6%)
        for _ in range(996):
            sla.record_event("svc-a", success=True)
        for _ in range(4):
            sla.record_event("svc-a", success=False)

        # svc-b: breaching (80%)
        for _ in range(8):
            sla.record_event("svc-b", success=True)
        for _ in range(2):
            sla.record_event("svc-b", success=False)

        report = sla.get_breach_report()
        names = [r["service"] for r in report]
        assert "svc-b" in names
        assert "svc-a" not in names

    def test_status_dict_completeness(self, sla):
        sla.record_event("svc", success=True)
        status = sla.get_sla_status("svc")
        assert set(status.keys()) >= {
            "service",
            "availability",
            "target",
            "breaching",
            "total_events",
            "failures",
        }


# ===========================================================================
# 2. SLACalculator + SLORecorder side-by-side
# ===========================================================================


class TestSLAWithSLORecorder:
    def test_both_record_same_endpoint(self, both):
        sla, slo = both
        sla.record_event("/api/health", success=True, latency_ms=15.0)
        slo.record("/api/health", 15.0, success=True)

        assert sla.get_availability("/api/health") == pytest.approx(1.0)
        status = slo.get_slo_status()
        assert "/api/health" in status

    def test_sla_availability_matches_slo_availability(self, both):
        sla, slo = both
        ep = "/api/v1/users"

        for _ in range(99):
            sla.record_event(ep, success=True)
            slo.record(ep, 100.0, success=True)
        sla.record_event(ep, success=False)
        slo.record(ep, 100.0, success=False)

        sla_avail = sla.get_availability(ep)
        slo_status = slo.get_slo_status()
        slo_avail = slo_status[ep].availability

        # Both should agree on 99% availability
        assert sla_avail == pytest.approx(slo_avail, abs=0.001)

    def test_sla_detects_breach_slo_does_not(self, both):
        """SLACalculator uses 99.5% target vs SLORecorder's 99%.
        A 99.3% availability should breach SLA but not SLO.
        """
        sla, slo = both
        ep = "/api/v2/items"

        for _ in range(993):
            sla.record_event(ep, success=True)
            slo.record(ep, 100.0, success=True)
        for _ in range(7):
            sla.record_event(ep, success=False)
            slo.record(ep, 100.0, success=False)

        sla_status = sla.get_sla_status(ep)
        slo_status = slo.get_slo_status()[ep]

        assert sla_status["breaching"] is True  # below 99.5%
        assert slo_status.availability_ok is True  # above 99%


# ===========================================================================
# 3. Multi-service tracking
# ===========================================================================


class TestMultiServiceTracking:
    def test_five_services_independent(self, sla):
        services = [f"svc-{i}" for i in range(5)]
        for svc in services:
            for _ in range(100):
                sla.record_event(svc, success=True)

        for svc in services:
            assert sla.get_availability(svc) == pytest.approx(1.0)

    def test_services_do_not_cross_contaminate(self, sla):
        # svc-x: 100% healthy
        for _ in range(100):
            sla.record_event("svc-x", success=True)
        # svc-y: 50% failing
        for _ in range(5):
            sla.record_event("svc-y", success=True)
        for _ in range(5):
            sla.record_event("svc-y", success=False)

        assert sla.get_availability("svc-x") == pytest.approx(1.0)
        assert sla.get_availability("svc-y") == pytest.approx(0.5)

    def test_all_services_returned_sorted(self, sla):
        for name in ["zebra", "apple", "mango"]:
            sla.record_event(name, success=True)
        services = sla.get_all_services()
        assert services == sorted(services)


# ===========================================================================
# 4. Breach alert end-to-end
# ===========================================================================


class TestBreachAlertEndToEnd:
    def test_alert_fires_when_availability_drops(self, sla):
        fired: list[dict] = []

        def on_breach(svc, avail, target):
            fired.append({"svc": svc, "avail": avail, "target": target})

        sla.register_alert_callback(on_breach)

        # Start healthy
        for _ in range(995):
            sla.record_event("api", success=True)

        assert len(fired) == 0

        # Now add enough failures to breach
        for _ in range(10):
            sla.record_event("api", success=False)

        assert len(fired) >= 1
        assert fired[-1]["svc"] == "api"
        assert fired[-1]["target"] == pytest.approx(0.995)

    def test_alert_contains_current_availability(self, sla):
        availabilities: list[float] = []
        sla.register_alert_callback(lambda svc, a, t: availabilities.append(a))

        # 90% availability
        for _ in range(9):
            sla.record_event("svc", success=True)
        sla.record_event("svc", success=False)

        assert any(a < 0.995 for a in availabilities)

    def test_no_alert_above_target(self, sla):
        fired = []
        sla.register_alert_callback(lambda *_: fired.append(True))

        for _ in range(1000):
            sla.record_event("svc", success=True)

        assert fired == []

    def test_breach_report_reflects_alert_state(self, sla):
        sla.register_alert_callback(lambda *_: None)  # no-op but registered

        for _ in range(8):
            sla.record_event("svc", success=True)
        for _ in range(2):
            sla.record_event("svc", success=False)

        report = sla.get_breach_report()
        assert any(r["service"] == "svc" for r in report)


# ===========================================================================
# 5. History + status consistency
# ===========================================================================


class TestHistoryConsistency:
    def test_history_count_matches_total_events(self, sla):
        for i in range(30):
            sla.record_event("svc", success=(i % 3 != 0), latency_ms=float(i))
        status = sla.get_sla_status("svc")
        history = sla.get_history("svc", limit=200)
        assert status["total_events"] == len(history)

    def test_history_failures_match_status_failures(self, sla):
        for _ in range(7):
            sla.record_event("svc", success=True)
        for _ in range(3):
            sla.record_event("svc", success=False)

        status = sla.get_sla_status("svc")
        history = sla.get_history("svc", limit=200)
        failure_count = sum(1 for e in history if not e["success"])
        assert status["failures"] == failure_count

    def test_history_latency_preserved(self, sla):
        latencies = [10.0, 20.5, 333.3]
        for lat in latencies:
            sla.record_event("svc", success=True, latency_ms=lat)
        h = sla.get_history("svc", limit=100)
        recorded_lats = sorted(e["latency_ms"] for e in h)
        assert recorded_lats == pytest.approx(sorted(latencies))
