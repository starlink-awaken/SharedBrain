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
# Test Synapse Heartbeat Bridge ≡ Test
# 内涵 ≝ {Test, Synapse, Heartbeat, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSynapseHeartbeatBridge)}
# 功能 ⊢ {Test_Synapse, Synapse_Heartbeat, Heartbeat_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import threading
import time

from nucleus.Z_Microkernel.mesh.synapse.synapse_heartbeat_bridge import (
    HeartbeatConfig,
    SynapseHeartbeatBridge,
)


def _healthy_check() -> bool:
    return True


def _failing_check() -> bool:
    return False


def _slow_check() -> bool:
    time.sleep(0.6)
    return True


def _error_check() -> bool:
    msg = "connection refused"
    raise ConnectionError(msg)


class TestRegisterUnregister:
    def test_register_synapse(self) -> None:
        bridge = SynapseHeartbeatBridge()
        bridge.register_synapse("s1", _healthy_check)
        assert bridge.get_status("s1") == "unknown"

    def test_register_multiple(self) -> None:
        bridge = SynapseHeartbeatBridge()
        bridge.register_synapse("s1", _healthy_check)
        bridge.register_synapse("s2", _failing_check)
        statuses = bridge.get_all_statuses()
        assert len(statuses) == 2
        assert "s1" in statuses
        assert "s2" in statuses

    def test_unregister_synapse(self) -> None:
        bridge = SynapseHeartbeatBridge()
        bridge.register_synapse("s1", _healthy_check)
        bridge.unregister_synapse("s1")
        assert bridge.get_status("s1") == "unknown"

    def test_unregister_nonexistent(self) -> None:
        bridge = SynapseHeartbeatBridge()
        bridge.unregister_synapse("nope")  # should not raise


class TestProbeOne:
    def test_probe_healthy(self) -> None:
        cfg = HeartbeatConfig(recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _healthy_check)
        result = bridge.probe_one("s1")
        assert result["synapse_id"] == "s1"
        assert result["status"] == "healthy"
        assert result["latency_ms"] >= 0
        assert result["error"] is None

    def test_probe_unregistered(self) -> None:
        bridge = SynapseHeartbeatBridge()
        result = bridge.probe_one("missing")
        assert result["status"] == "unknown"
        assert result["error"] == "not registered"

    def test_probe_failing_auto_degrade(self) -> None:
        cfg = HeartbeatConfig(failure_threshold=2)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _failing_check)
        bridge.probe_one("s1")
        assert bridge.get_status("s1") != "degraded"
        bridge.probe_one("s1")
        assert bridge.get_status("s1") == "degraded"

    def test_probe_exception_counts_as_failure(self) -> None:
        cfg = HeartbeatConfig(failure_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _error_check)
        result = bridge.probe_one("s1")
        assert result["error"] is not None
        assert bridge.get_status("s1") == "degraded"

    def test_probe_recovery(self) -> None:
        cfg = HeartbeatConfig(failure_threshold=1, recovery_threshold=2)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _failing_check)
        bridge.probe_one("s1")
        assert bridge.get_status("s1") == "degraded"
        # Replace with healthy check
        bridge.unregister_synapse("s1")
        bridge.register_synapse("s1", _healthy_check)
        # Force degraded state
        with bridge._lock:
            bridge._synapses["s1"]["status"] = "degraded"
        bridge.probe_one("s1")
        assert bridge.get_status("s1") == "degraded"  # only 1 success
        bridge.probe_one("s1")
        assert bridge.get_status("s1") == "healthy"  # 2 successes -> recovered

    def test_latency_based_degradation(self) -> None:
        cfg = HeartbeatConfig(degradation_threshold_ms=100.0, recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _slow_check)
        result = bridge.probe_one("s1")
        assert result["latency_ms"] > 100.0
        assert result["status"] == "degraded"


class TestProbeAll:
    def test_probe_all_multiple(self) -> None:
        cfg = HeartbeatConfig(recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _healthy_check)
        bridge.register_synapse("s2", _healthy_check)
        results = bridge.probe_all()
        assert len(results) == 2
        assert results["s1"]["status"] == "healthy"
        assert results["s2"]["status"] == "healthy"

    def test_probe_all_mixed(self) -> None:
        cfg = HeartbeatConfig(failure_threshold=1, recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("ok", _healthy_check)
        bridge.register_synapse("bad", _failing_check)
        results = bridge.probe_all()
        assert results["ok"]["status"] == "healthy"
        assert results["bad"]["status"] == "degraded"


class TestHeartbeatLoop:
    def test_start_stop(self) -> None:
        cfg = HeartbeatConfig(interval_s=0.05, recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        probed = threading.Event()

        def check() -> bool:
            probed.set()
            return True

        bridge.register_synapse("s1", check)
        bridge.start_heartbeat_loop()
        assert probed.wait(timeout=2.0)
        bridge.stop_heartbeat_loop()
        assert bridge.get_status("s1") == "healthy"

    def test_double_start(self) -> None:
        cfg = HeartbeatConfig(interval_s=0.05)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _healthy_check)
        bridge.start_heartbeat_loop()
        bridge.start_heartbeat_loop()  # should not raise or start second thread
        bridge.stop_heartbeat_loop()


class TestStatusQueries:
    def test_get_degraded_list(self) -> None:
        cfg = HeartbeatConfig(failure_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("ok", _healthy_check)
        bridge.register_synapse("bad", _failing_check)
        bridge.probe_all()
        degraded = bridge.get_degraded()
        assert "bad" in degraded
        assert "ok" not in degraded

    def test_get_latency_history(self) -> None:
        cfg = HeartbeatConfig(recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _healthy_check)
        bridge.probe_one("s1")
        bridge.probe_one("s1")
        bridge.probe_one("s1")
        history = bridge.get_latency_history("s1", limit=2)
        assert len(history) == 2

    def test_get_latency_history_empty(self) -> None:
        bridge = SynapseHeartbeatBridge()
        assert bridge.get_latency_history("nope") == []

    def test_health_summary(self) -> None:
        cfg = HeartbeatConfig(failure_threshold=1, recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("ok", _healthy_check)
        bridge.register_synapse("bad", _failing_check)
        bridge.probe_all()
        summary = bridge.get_health_summary()
        assert summary["total"] == 2
        assert summary["healthy"] == 1
        assert summary["degraded"] == 1
        assert summary["avg_latency"] >= 0


class TestConcurrency:
    def test_concurrent_probe_all(self) -> None:
        cfg = HeartbeatConfig(recovery_threshold=1)
        bridge = SynapseHeartbeatBridge(config=cfg)
        for i in range(5):
            bridge.register_synapse(f"s{i}", _healthy_check)

        errors: list[str] = []

        def run_probes() -> None:
            try:
                for _ in range(10):
                    bridge.probe_all()
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=run_probes) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert not errors


class TestCustomConfig:
    def test_custom_thresholds(self) -> None:
        cfg = HeartbeatConfig(
            interval_s=1.0,
            degradation_threshold_ms=10.0,
            failure_threshold=5,
            recovery_threshold=3,
        )
        bridge = SynapseHeartbeatBridge(config=cfg)
        bridge.register_synapse("s1", _failing_check)
        # Need 5 failures for degradation
        for _ in range(4):
            bridge.probe_one("s1")
        assert bridge.get_status("s1") != "degraded"
        bridge.probe_one("s1")
        assert bridge.get_status("s1") == "degraded"
