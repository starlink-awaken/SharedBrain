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
# Test Compute Pool Shard ≡ Test
# 内涵 ≝ {Test, Compute, Pool, Shard}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestComputePoolShard)}
# 功能 ⊢ {Test_Compute, Compute_Pool, Pool_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# description: Tests for ComputePoolSharding
# ---

import threading

import pytest

from organs.D_Execution.organs.engine.compute_pool_shard import (
    ComputePoolSharding,
    ComputeShard,
    ShardStrategy,
)


@pytest.fixture()
def pool() -> ComputePoolSharding:
    return ComputePoolSharding()


# ---- ShardStrategy enum ----


class TestShardStrategyEnum:
    def test_all_strategies_exist(self) -> None:
        assert set(ShardStrategy) == {
            ShardStrategy.HASH,
            ShardStrategy.RANGE,
            ShardStrategy.ROUND_ROBIN,
            ShardStrategy.LOCALITY,
        }


# ---- create_shard ----


class TestCreateShard:
    def test_create_shard_basic(self, pool: ComputePoolSharding) -> None:
        shard = pool.create_shard("s1", 10)
        assert isinstance(shard, ComputeShard)
        assert shard.shard_id == "s1"
        assert shard.capacity == 10
        assert shard.used == 0
        assert shard.workers == []

    def test_create_duplicate_raises(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 5)
        with pytest.raises(ValueError, match="already exists"):
            pool.create_shard("s1", 5)

    def test_create_zero_capacity_raises(self, pool: ComputePoolSharding) -> None:
        with pytest.raises(ValueError, match="positive"):
            pool.create_shard("s1", 0)

    def test_create_negative_capacity_raises(self, pool: ComputePoolSharding) -> None:
        with pytest.raises(ValueError, match="positive"):
            pool.create_shard("s1", -3)


# ---- remove_shard ----


class TestRemoveShard:
    def test_remove_existing(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 5)
        pool.remove_shard("s1")
        # can re-create after removal
        pool.create_shard("s1", 5)

    def test_remove_nonexistent_raises(self, pool: ComputePoolSharding) -> None:
        with pytest.raises(KeyError, match="not found"):
            pool.remove_shard("nope")

    def test_remove_cleans_worker_map(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        pool.assign_worker("w1", ShardStrategy.HASH)
        pool.remove_shard("s1")
        # worker should no longer be tracked
        pool.create_shard("s2", 10)
        pool.assign_worker("w1", ShardStrategy.HASH)  # no duplicate error


# ---- assign_worker ----


class TestAssignWorker:
    def test_assign_hash(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        sid = pool.assign_worker("w1", ShardStrategy.HASH)
        assert sid == "s1"

    def test_assign_round_robin(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("a", 10)
        pool.create_shard("b", 10)
        assigned: set[str] = set()
        for i in range(4):
            sid = pool.assign_worker(f"w{i}", ShardStrategy.ROUND_ROBIN)
            assigned.add(sid)
        assert len(assigned) == 2  # both shards used

    def test_assign_range_picks_least_loaded(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        pool.create_shard("s2", 10)
        pool.assign_worker("w0", ShardStrategy.RANGE)
        pool.assign_worker("w1", ShardStrategy.RANGE)
        # second worker should go to the less-loaded shard
        loads = pool.get_shard_load()
        assert max(loads.values()) <= 0.2

    def test_assign_locality(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        sid = pool.assign_worker("w1", ShardStrategy.LOCALITY)
        assert sid == "s1"

    def test_assign_no_shards_raises(self, pool: ComputePoolSharding) -> None:
        with pytest.raises(RuntimeError, match="No shards"):
            pool.assign_worker("w1", ShardStrategy.HASH)

    def test_assign_duplicate_worker_raises(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        pool.assign_worker("w1", ShardStrategy.HASH)
        with pytest.raises(ValueError, match="already assigned"):
            pool.assign_worker("w1", ShardStrategy.HASH)

    def test_assign_at_capacity_raises(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 1)
        pool.assign_worker("w1", ShardStrategy.HASH)
        with pytest.raises(RuntimeError, match="capacity"):
            pool.assign_worker("w2", ShardStrategy.HASH)


# ---- rebalance ----


class TestRebalance:
    def test_rebalance_moves_workers(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        pool.create_shard("s2", 10)
        for i in range(4):
            pool.assign_worker(f"w{i}", ShardStrategy.HASH)
        pool.rebalance()
        loads = pool.get_shard_load()
        # after rebalance each shard should have 2 workers
        assert all(v == pytest.approx(0.2) for v in loads.values())

    def test_rebalance_empty_pool(self, pool: ComputePoolSharding) -> None:
        assert pool.rebalance() == {}


# ---- get_shard_load ----


class TestGetShardLoad:
    def test_empty_shard_load_zero(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        assert pool.get_shard_load() == {"s1": 0.0}

    def test_load_reflects_workers(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 4)
        pool.assign_worker("w1", ShardStrategy.HASH)
        assert pool.get_shard_load()["s1"] == pytest.approx(0.25)


# ---- set_quota ----


class TestSetQuota:
    def test_set_quota_limits_capacity(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 100)
        pool.set_quota("s1", 1)
        pool.assign_worker("w1", ShardStrategy.HASH)
        with pytest.raises(RuntimeError, match="capacity"):
            pool.assign_worker("w2", ShardStrategy.HASH)

    def test_set_quota_nonexistent_raises(self, pool: ComputePoolSharding) -> None:
        with pytest.raises(KeyError, match="not found"):
            pool.set_quota("nope", 5)

    def test_set_quota_zero_raises(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 10)
        with pytest.raises(ValueError, match="positive"):
            pool.set_quota("s1", 0)


# ---- priority_preempt ----


class TestPriorityPreempt:
    def test_preempt_when_space_available(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 2)
        pool.assign_worker("w1", ShardStrategy.HASH)
        evicted = pool.priority_preempt("hp1", "s1")
        assert evicted is None

    def test_preempt_evicts_worker(self, pool: ComputePoolSharding) -> None:
        pool.create_shard("s1", 1)
        pool.assign_worker("w1", ShardStrategy.HASH)
        evicted = pool.priority_preempt("hp1", "s1")
        assert evicted == "w1"

    def test_preempt_nonexistent_shard_raises(self, pool: ComputePoolSharding) -> None:
        with pytest.raises(KeyError, match="not found"):
            pool.priority_preempt("hp1", "nope")


# ---- cross_pool_balance ----


class TestCrossPoolBalance:
    def test_cross_pool_transfers(self) -> None:
        pool_a = ComputePoolSharding()
        pool_b = ComputePoolSharding()
        pool_a.create_shard("a1", 10)
        pool_b.create_shard("b1", 10)
        for i in range(8):
            pool_a.assign_worker(f"w{i}", ShardStrategy.HASH)
        transfers = pool_a.cross_pool_balance(pool_b)
        assert len(transfers) >= 1
        assert transfers[0]["direction"] == "self_to_other"

    def test_cross_pool_balanced_no_transfers(self) -> None:
        pool_a = ComputePoolSharding()
        pool_b = ComputePoolSharding()
        pool_a.create_shard("a1", 10)
        pool_b.create_shard("b1", 10)
        pool_a.assign_worker("w1", ShardStrategy.HASH)
        pool_b.assign_worker("w2", ShardStrategy.HASH)
        transfers = pool_a.cross_pool_balance(pool_b)
        assert transfers == []


# ---- thread safety ----


class TestThreadSafety:
    def test_concurrent_assign(self) -> None:
        pool = ComputePoolSharding()
        pool.create_shard("s1", 500)
        pool.create_shard("s2", 500)
        errors: list[Exception] = []

        def assign(wid: str) -> None:
            try:
                pool.assign_worker(wid, ShardStrategy.ROUND_ROBIN)
            except (RuntimeError, ValueError) as exc:
                errors.append(exc)

        threads = [threading.Thread(target=assign, args=(f"w{i}",)) for i in range(50)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert not errors
        total = sum(v for v in pool.get_shard_load().values())
        assert total > 0
