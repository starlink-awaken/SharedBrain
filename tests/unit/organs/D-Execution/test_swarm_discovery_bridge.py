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
# Test Swarm Discovery Bridge ≡ Test
# 内涵 ≝ {Test, Swarm, Discovery, Bridge}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSwarmDiscoveryBridge)}
# 功能 ⊢ {Test_Swarm, Swarm_Discovery, Discovery_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import threading
import time

from organs.D_Execution.organs.engine.swarm_discovery_bridge import SwarmDiscoveryBridge


class TestWorkerRegistration:
    def test_register_and_discover(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.register_worker("w1", "10.0.0.1", 5000, ["gpu", "cpu"])
        workers = bridge.discover_workers()
        assert len(workers) == 1
        assert workers[0]["worker_id"] == "w1"
        assert workers[0]["host"] == "10.0.0.1"

    def test_register_multiple_workers(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.register_worker("w1", "10.0.0.1", 5000, ["gpu"])
        bridge.register_worker("w2", "10.0.0.2", 5001, ["cpu"])
        assert bridge.get_worker_count() == 2

    def test_discover_filter_by_capability(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.register_worker("w1", "10.0.0.1", 5000, ["gpu", "cpu"])
        bridge.register_worker("w2", "10.0.0.2", 5001, ["cpu"])
        gpu_workers = bridge.discover_workers(capability="gpu")
        assert len(gpu_workers) == 1
        assert gpu_workers[0]["worker_id"] == "w1"

    def test_discover_no_capability_match(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.register_worker("w1", "10.0.0.1", 5000, ["gpu"])
        assert bridge.discover_workers(capability="tpu") == []

    def test_remove_worker(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.register_worker("w1", "10.0.0.1", 5000, ["gpu"])
        assert bridge.remove_worker("w1") is True
        assert bridge.get_worker_count() == 0

    def test_remove_nonexistent_worker(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        assert bridge.remove_worker("ghost") is False

    def test_worker_count_empty(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        assert bridge.get_worker_count() == 0


class TestCRDTOperations:
    def test_update_and_get_config(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.update_config("batch_size", "32")
        state = bridge.get_state()
        assert state["lww"]["batch_size"]["value"] == "32"

    def test_increment_counter(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.increment_counter("tasks_done", 5)
        bridge.increment_counter("tasks_done", 3)
        state = bridge.get_state()
        assert state["gcounter"]["tasks_done"]["node-1"] == 8

    def test_lww_merge_newer_wins(self) -> None:
        b1 = SwarmDiscoveryBridge("node-1")
        b2 = SwarmDiscoveryBridge("node-2")
        b1.update_config("mode", "old")
        time.sleep(0.01)
        b2.update_config("mode", "new")
        b1.sync_state(b2.get_state())
        assert b1.get_state()["lww"]["mode"]["value"] == "new"

    def test_lww_merge_older_loses(self) -> None:
        b1 = SwarmDiscoveryBridge("node-1")
        b2 = SwarmDiscoveryBridge("node-2")
        b2.update_config("mode", "old")
        time.sleep(0.01)
        b1.update_config("mode", "new")
        b1.sync_state(b2.get_state())
        assert b1.get_state()["lww"]["mode"]["value"] == "new"

    def test_gcounter_merge_takes_max(self) -> None:
        b1 = SwarmDiscoveryBridge("node-1")
        b2 = SwarmDiscoveryBridge("node-2")
        b1.increment_counter("tasks", 10)
        b2.increment_counter("tasks", 7)
        b1.sync_state(b2.get_state())
        state = b1.get_state()
        assert state["gcounter"]["tasks"]["node-1"] == 10
        assert state["gcounter"]["tasks"]["node-2"] == 7

    def test_state_convergence_bidirectional(self) -> None:
        b1 = SwarmDiscoveryBridge("node-1")
        b2 = SwarmDiscoveryBridge("node-2")
        b1.increment_counter("x", 3)
        b2.increment_counter("x", 5)
        b1.update_config("k", "v1")
        time.sleep(0.01)
        b2.update_config("k", "v2")
        b1.sync_state(b2.get_state())
        b2.sync_state(b1.get_state())
        assert b1.get_state() == b2.get_state()


class TestHealthCheck:
    def test_health_check_alive(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.register_worker("w1", "10.0.0.1", 5000, ["gpu"])
        status = bridge.health_check()
        assert status["w1"] == "alive"

    def test_health_check_stale(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        bridge.STALE_THRESHOLD_S = 0.0
        bridge.register_worker("w1", "10.0.0.1", 5000, ["gpu"])
        time.sleep(0.01)
        status = bridge.health_check()
        assert status["w1"] == "stale"


class TestConcurrency:
    def test_concurrent_register_discover(self) -> None:
        bridge = SwarmDiscoveryBridge("node-1")
        errors: list[str] = []

        def register_batch(start: int) -> None:
            try:
                for i in range(start, start + 50):
                    bridge.register_worker(f"w{i}", "10.0.0.1", 5000 + i, ["cpu"])
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=register_batch, args=(i * 50,)) for i in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert not errors
        assert bridge.get_worker_count() == 200
