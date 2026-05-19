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
# Test Synapse Health Probe ≡ Test
# 内涵 ≝ {Test, Synapse, Health, Probe}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseHealthProbe)}
# 功能 ⊢ {Test_Synapse, Synapse_Health, Health_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# description: Tests for SynapseHealthProbe
# ---

import threading
import time

import pytest

from nucleus.Z_Microkernel.mesh.synapse.synapse_health_probe import (
    HealthStatus,
    SynapseHealthProbe,
)


@pytest.fixture()
def probe() -> SynapseHealthProbe:
    return SynapseHealthProbe()


def _ok_check() -> bool:
    return True


def _fail_check() -> bool:
    return False


def _slow_check() -> bool:
    time.sleep(0.05)
    return True


def _error_check() -> bool:
    raise RuntimeError("connection lost")


# ---- HealthStatus enum ----


class TestHealthStatusEnum:
    def test_all_statuses(self) -> None:
        assert set(HealthStatus) == {
            HealthStatus.HEALTHY,
            HealthStatus.DEGRADED,
            HealthStatus.UNHEALTHY,
            HealthStatus.UNKNOWN,
        }


# ---- register / unregister ----


class TestRegistration:
    def test_register_synapse(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        result = probe.probe("syn1")
        assert result.status == HealthStatus.HEALTHY

    def test_register_duplicate_raises(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        with pytest.raises(ValueError, match="already registered"):
            probe.register_synapse("syn1", _ok_check)

    def test_unregister(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        probe.unregister_synapse("syn1")
        with pytest.raises(KeyError, match="not registered"):
            probe.probe("syn1")

    def test_unregister_nonexistent_raises(self, probe: SynapseHealthProbe) -> None:
        with pytest.raises(KeyError, match="not registered"):
            probe.unregister_synapse("nope")

    def test_register_with_capabilities(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check, capabilities={"bandwidth": 100})
        caps = probe.capability_declaration("syn1")
        assert caps == {"bandwidth": 100}


# ---- probe ----


class TestProbe:
    def test_probe_healthy(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        result = probe.probe("syn1")
        assert result.status == HealthStatus.HEALTHY
        assert result.latency_ms >= 0
        assert result.error_msg is None

    def test_probe_unhealthy(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _fail_check)
        result = probe.probe("syn1")
        assert result.status == HealthStatus.UNHEALTHY

    def test_probe_error(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _error_check)
        result = probe.probe("syn1")
        assert result.status == HealthStatus.UNHEALTHY
        assert "connection lost" in (result.error_msg or "")

    def test_probe_nonexistent_raises(self, probe: SynapseHealthProbe) -> None:
        with pytest.raises(KeyError, match="not registered"):
            probe.probe("nope")

    def test_probe_measures_latency(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _slow_check)
        result = probe.probe("syn1")
        assert result.latency_ms >= 40  # at least ~50ms sleep


# ---- probe_all ----


class TestProbeAll:
    def test_probe_all(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("a", _ok_check)
        probe.register_synapse("b", _fail_check)
        results = probe.probe_all()
        assert results["a"].status == HealthStatus.HEALTHY
        assert results["b"].status == HealthStatus.UNHEALTHY

    def test_probe_all_empty(self, probe: SynapseHealthProbe) -> None:
        assert probe.probe_all() == {}


# ---- get_degraded ----


class TestGetDegraded:
    def test_no_degraded_initially(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        probe.probe("syn1")
        assert probe.get_degraded() == []

    def test_degraded_after_auto_degrade(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _slow_check)
        probe.probe("syn1")
        probe.auto_degrade("syn1", threshold_ms=1.0)
        assert "syn1" in probe.get_degraded()


# ---- auto_degrade / auto_recover ----


class TestAutoDegradeRecover:
    def test_auto_degrade_sets_status(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _slow_check)
        probe.probe("syn1")
        probe.auto_degrade("syn1", threshold_ms=1.0)
        history = probe.get_health_history("syn1")
        assert history[-1].status == HealthStatus.DEGRADED

    def test_auto_degrade_nonexistent_raises(self, probe: SynapseHealthProbe) -> None:
        with pytest.raises(KeyError, match="not registered"):
            probe.auto_degrade("nope", 10.0)

    def test_auto_recover_clears_degraded(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        probe.probe("syn1")
        probe.auto_degrade("syn1", threshold_ms=0.0)
        probe.auto_recover("syn1")
        assert "syn1" not in probe.get_degraded()
        history = probe.get_health_history("syn1")
        assert history[-1].status == HealthStatus.HEALTHY

    def test_auto_recover_nonexistent_raises(self, probe: SynapseHealthProbe) -> None:
        with pytest.raises(KeyError, match="not registered"):
            probe.auto_recover("nope")


# ---- get_health_history ----


class TestHealthHistory:
    def test_history_grows(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        for _ in range(5):
            probe.probe("syn1")
        assert len(probe.get_health_history("syn1", limit=10)) == 5

    def test_history_limit(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        for _ in range(10):
            probe.probe("syn1")
        assert len(probe.get_health_history("syn1", limit=3)) == 3

    def test_history_nonexistent_raises(self, probe: SynapseHealthProbe) -> None:
        with pytest.raises(KeyError, match="not registered"):
            probe.get_health_history("nope")


# ---- capability_declaration ----


class TestCapabilityDeclaration:
    def test_default_empty(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check)
        assert probe.capability_declaration("syn1") == {}

    def test_with_capabilities(self, probe: SynapseHealthProbe) -> None:
        probe.register_synapse("syn1", _ok_check, capabilities={"version": "2.0"})
        caps = probe.capability_declaration("syn1")
        assert caps["version"] == "2.0"

    def test_capability_nonexistent_raises(self, probe: SynapseHealthProbe) -> None:
        with pytest.raises(KeyError, match="not registered"):
            probe.capability_declaration("nope")


# ---- thread safety ----


class TestThreadSafety:
    def test_concurrent_probes(self) -> None:
        shp = SynapseHealthProbe()
        for i in range(20):
            shp.register_synapse(f"s{i}", _ok_check)
        errors: list[Exception] = []

        def do_probe(sid: str) -> None:
            try:
                shp.probe(sid)
            except (KeyError, RuntimeError) as exc:
                errors.append(exc)

        threads = [threading.Thread(target=do_probe, args=(f"s{i}",)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert not errors
