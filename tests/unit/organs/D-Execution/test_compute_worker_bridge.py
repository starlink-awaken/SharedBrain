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
# Test Compute Worker Bridge ≡ Test
# 内涵 ≝ {Test, Compute, Worker, Bridge}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestComputeWorkerBridge)}
# 功能 ⊢ {Test_Compute, Compute_Worker, Worker_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import threading
import time

from organs.D_Execution.organs.engine.compute_worker_bridge import (
    ComputeWorkerBridge,
    WorkerRecord,
)


class TestRegistration:
    def test_register_worker(self) -> None:
        bridge = ComputeWorkerBridge()
        rec = bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        assert isinstance(rec, WorkerRecord)
        assert rec.worker_id == "w1"
        assert rec.status == "idle"
        assert rec.shard_id is None

    def test_unregister_worker(self) -> None:
        bridge = ComputeWorkerBridge()
        bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        assert bridge.unregister_worker("w1") is True

    def test_unregister_nonexistent(self) -> None:
        bridge = ComputeWorkerBridge()
        assert bridge.unregister_worker("ghost") is False


class TestHeartbeat:
    def test_heartbeat_updates_timestamp(self) -> None:
        bridge = ComputeWorkerBridge()
        rec = bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        old_hb = rec.last_heartbeat
        time.sleep(0.01)
        assert bridge.heartbeat("w1") is True
        assert rec.last_heartbeat > old_hb

    def test_heartbeat_nonexistent(self) -> None:
        bridge = ComputeWorkerBridge()
        assert bridge.heartbeat("ghost") is False


class TestShardAssignment:
    def test_assign_to_shard(self) -> None:
        bridge = ComputeWorkerBridge()
        bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        assert bridge.assign_to_shard("w1", "shard-A") is True
        workers = bridge.get_shard_workers("shard-A")
        assert len(workers) == 1
        assert workers[0].status == "active"

    def test_assign_nonexistent(self) -> None:
        bridge = ComputeWorkerBridge()
        assert bridge.assign_to_shard("ghost", "shard-A") is False

    def test_get_unassigned_workers(self) -> None:
        bridge = ComputeWorkerBridge()
        bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        bridge.register_worker("w2", "10.0.0.2", 5001, 100)
        bridge.assign_to_shard("w1", "shard-A")
        unassigned = bridge.get_unassigned_workers()
        assert len(unassigned) == 1
        assert unassigned[0].worker_id == "w2"

    def test_auto_assign_distributes(self) -> None:
        bridge = ComputeWorkerBridge()
        for i in range(4):
            bridge.register_worker(f"w{i}", "10.0.0.1", 5000 + i, 50)
        result = bridge.auto_assign({"shard-A": 100, "shard-B": 100})
        total = sum(len(wids) for wids in result.values())
        assert total == 4
        assert len(bridge.get_unassigned_workers()) == 0


class TestDrainAndStale:
    def test_drain_worker(self) -> None:
        bridge = ComputeWorkerBridge()
        bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        assert bridge.drain_worker("w1") is True
        workers = bridge.get_unassigned_workers()
        assert workers[0].status == "draining"

    def test_drain_nonexistent(self) -> None:
        bridge = ComputeWorkerBridge()
        assert bridge.drain_worker("ghost") is False

    def test_stale_worker_detection(self) -> None:
        bridge = ComputeWorkerBridge()
        bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        # Artificially age the heartbeat
        bridge._workers["w1"].last_heartbeat = time.time() - 120
        stale = bridge.get_stale_workers(timeout_s=60.0)
        assert "w1" in stale

    def test_fresh_worker_not_stale(self) -> None:
        bridge = ComputeWorkerBridge()
        bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        assert bridge.get_stale_workers(timeout_s=60.0) == []


class TestLoadManagement:
    def test_load_map(self) -> None:
        bridge = ComputeWorkerBridge()
        rec = bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        bridge.assign_to_shard("w1", "shard-A")
        rec.current_load = 70
        load = bridge.get_load_map()
        assert abs(load["shard-A"] - 0.7) < 0.01

    def test_rebalance_moves_worker(self) -> None:
        bridge = ComputeWorkerBridge()
        # Overloaded shard
        r1 = bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        bridge.assign_to_shard("w1", "shard-A")
        r1.current_load = 95
        # Underloaded shard
        r2 = bridge.register_worker("w2", "10.0.0.2", 5001, 100)
        bridge.assign_to_shard("w2", "shard-B")
        r2.current_load = 10
        moves = bridge.rebalance(target_load=0.7)
        assert len(moves) >= 1
        moved_worker, from_s, to_s = moves[0]
        assert from_s == "shard-A"
        assert to_s == "shard-B"

    def test_rebalance_no_move_when_balanced(self) -> None:
        bridge = ComputeWorkerBridge()
        r1 = bridge.register_worker("w1", "10.0.0.1", 5000, 100)
        bridge.assign_to_shard("w1", "shard-A")
        r1.current_load = 50
        r2 = bridge.register_worker("w2", "10.0.0.2", 5001, 100)
        bridge.assign_to_shard("w2", "shard-B")
        r2.current_load = 50
        moves = bridge.rebalance(target_load=0.7)
        assert moves == []


class TestConcurrency:
    def test_concurrent_register_heartbeat(self) -> None:
        bridge = ComputeWorkerBridge()
        errors: list[str] = []

        def register_batch(start: int) -> None:
            try:
                for i in range(start, start + 50):
                    bridge.register_worker(f"w{i}", "10.0.0.1", 5000 + i, 100)
                    bridge.heartbeat(f"w{i}")
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=register_batch, args=(i * 50,)) for i in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert not errors
        assert len(bridge._workers) == 200
