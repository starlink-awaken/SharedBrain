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
# Test Compute Pool ≡ Test
# 内涵 ≝ {Test, Compute, Pool}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestComputePool)}
# 功能 ⊢ {Test_Compute, Compute_Pool, Pool_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from organs.D_Execution.organs.engine.compute_pool import (
    ComputePool,
    PoolWorker,
    ScalingDecision,
    WorkerStatus,
)


class TestInit:
    def test_min_workers_created(self):
        pool = ComputePool(min_workers=3, max_workers=10)
        assert pool.get_stats()["total_workers"] == 3

    def test_default_single_worker(self):
        pool = ComputePool()
        assert pool.get_stats()["total_workers"] == 1


class TestAddRemove:
    def test_add_worker(self):
        pool = ComputePool(min_workers=1, max_workers=5)
        w = pool.add_worker()
        assert w is not None
        assert pool.get_stats()["total_workers"] == 2

    def test_add_beyond_max(self):
        pool = ComputePool(min_workers=2, max_workers=2)
        assert pool.add_worker() is None

    def test_remove_worker(self):
        pool = ComputePool(min_workers=1, max_workers=5)
        w = pool.add_worker()
        assert pool.remove_worker(w.worker_id) is True
        assert pool.get_stats()["total_workers"] == 1

    def test_cannot_remove_below_min(self):
        pool = ComputePool(min_workers=1, max_workers=5)
        wid = pool.get_idle_worker()
        assert pool.remove_worker(wid) is False


class TestTaskAssignment:
    def test_assign_and_release(self):
        pool = ComputePool()
        wid = pool.get_idle_worker()
        assert pool.assign_task(wid, 0.5) is True
        assert pool.get_stats()["busy"] == 1
        assert pool.release_task(wid, 0.5) is True
        assert pool.get_stats()["idle"] == 1

    def test_over_capacity_rejected(self):
        pool = ComputePool()
        wid = pool.get_idle_worker()
        pool.assign_task(wid, 1.0)
        assert pool.assign_task(wid, 0.1) is False

    def test_tasks_completed_counter(self):
        pool = ComputePool()
        wid = pool.get_idle_worker()
        pool.assign_task(wid, 0.5)
        pool.release_task(wid, 0.5)
        pool.assign_task(wid, 0.3)
        pool.release_task(wid, 0.3)
        assert pool.get_stats()["total_completed"] == 2


class TestScaling:
    def test_scale_up_when_busy(self):
        pool = ComputePool(min_workers=1, max_workers=5, scale_up_threshold=0.5)
        wid = pool.get_idle_worker()
        pool.assign_task(wid, 0.9)
        decision = pool.evaluate_scaling()
        assert decision.action == "scale_up"

    def test_scale_down_when_idle(self):
        pool = ComputePool(min_workers=1, max_workers=5, scale_down_threshold=0.3)
        pool.add_worker()
        decision = pool.evaluate_scaling()
        assert decision.action == "scale_down"

    def test_no_scaling_within_thresholds(self):
        pool = ComputePool(
            min_workers=1, max_workers=5, scale_up_threshold=0.9, scale_down_threshold=0.1
        )
        wid = pool.get_idle_worker()
        pool.assign_task(wid, 0.5)
        decision = pool.evaluate_scaling()
        assert decision.action == "none"

    def test_auto_scale_up(self):
        pool = ComputePool(min_workers=1, max_workers=5, scale_up_threshold=0.5)
        wid = pool.get_idle_worker()
        pool.assign_task(wid, 0.9)
        decision = pool.auto_scale()
        assert decision.action == "scale_up"
        assert pool.get_stats()["total_workers"] == 2


class TestStats:
    def test_utilization(self):
        pool = ComputePool(min_workers=2)
        wid = pool.get_idle_worker()
        pool.assign_task(wid, 0.5)
        stats = pool.get_stats()
        assert 0 < stats["utilization"] < 1

    def test_scaling_history(self):
        pool = ComputePool()
        pool.evaluate_scaling()
        pool.evaluate_scaling()
        assert len(pool.get_scaling_history()) == 2


class TestDataclasses:
    def test_pool_worker_defaults(self):
        pw = PoolWorker(worker_id="w1")
        assert pw.status == WorkerStatus.IDLE
        assert pw.tasks_completed == 0

    def test_scaling_decision_defaults(self):
        sd = ScalingDecision(action="none")
        assert sd.current_workers == 0
        assert sd.reason == ""
