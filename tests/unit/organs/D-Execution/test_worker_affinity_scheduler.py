from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for WorkerAffinityScheduler — affinity-aware scheduling with
  data-locality, performance history, and automatic rebalancing.
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Worker Affinity Scheduler ≡ Test
# 内涵 ≝ {Test, Worker, Affinity, Scheduler}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerAffinityScheduler)}
# 功能 ⊢ {Test_Worker, Worker_Affinity, Affinity_Init}
# =============================================================================



import threading
import unittest

# Module under test
from organs.D_Execution.organs.engine.worker_affinity_scheduler import (
    AffinityRule,
    AffinityType,
    WorkerAffinityScheduler,
    WorkerProfile,
)

# ─── Helpers ──────────────────────────────────────────────────────────────


def _sched() -> WorkerAffinityScheduler:
    """Fresh scheduler instance."""
    return WorkerAffinityScheduler()


def _profile(
    wid: str = "w1",
    labels: dict[str, str] | None = None,
    capacity: float = 10.0,
    load: float = 0.0,
    perf: list[float] | None = None,
    locality: set[str] | None = None,
) -> WorkerProfile:
    return WorkerProfile(
        worker_id=wid,
        labels=labels or {},
        capacity=capacity,
        current_load=load,
        performance_history=perf or [],
        data_locality=locality or set(),
    )


# ─── Test classes ─────────────────────────────────────────────────────────


class TestAffinityRuleDataclass(unittest.TestCase):
    """AffinityRule field defaults and weight clamping."""

    def test_default_values(self) -> None:
        r = AffinityRule(worker_id="w1")
        self.assertEqual(r.affinity_type, AffinityType.SOFT)
        self.assertEqual(r.weight, 0.5)

    def test_weight_clamped_above_1(self) -> None:
        r = AffinityRule(worker_id="w1", weight=5.0)
        self.assertEqual(r.weight, 1.0)

    def test_weight_clamped_below_0(self) -> None:
        r = AffinityRule(worker_id="w1", weight=-2.0)
        self.assertEqual(r.weight, 0.0)


class TestWorkerRegistration(unittest.TestCase):
    """register_worker / unregister_worker."""

    def test_register_and_load(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=10, load=3))
        loads = s.get_worker_load()
        self.assertAlmostEqual(loads["w1"], 0.3)

    def test_register_empty_id_raises(self) -> None:
        with self.assertRaises(ValueError):
            _sched().register_worker(_profile(""))

    def test_unregister_existing(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1"))
        s.unregister_worker("w1")
        self.assertEqual(s.get_worker_load(), {})

    def test_unregister_missing_raises(self) -> None:
        with self.assertRaises(KeyError):
            _sched().unregister_worker("ghost")

    def test_unregister_also_removes_rule(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1"))
        s.add_affinity_rule(AffinityRule(worker_id="w1"))
        s.unregister_worker("w1")
        with self.assertRaises(KeyError):
            s.remove_affinity_rule("w1")


class TestAffinityRules(unittest.TestCase):
    """add_affinity_rule / remove_affinity_rule."""

    def test_add_and_remove(self) -> None:
        s = _sched()
        s.add_affinity_rule(AffinityRule(worker_id="w1"))
        s.remove_affinity_rule("w1")  # should not raise

    def test_remove_missing_raises(self) -> None:
        with self.assertRaises(KeyError):
            _sched().remove_affinity_rule("ghost")


class TestScheduleBasic(unittest.TestCase):
    """Basic scheduling paths."""

    def test_no_workers_returns_none(self) -> None:
        self.assertIsNone(_sched().schedule({"gpu": "true"}, set()))

    def test_single_worker_returns_it(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1"))
        self.assertEqual(s.schedule(), "w1")

    def test_prefers_less_loaded_worker(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=10, load=9))
        s.register_worker(_profile("w2", capacity=10, load=1))
        result = s.schedule()
        self.assertEqual(result, "w2")

    def test_prefers_data_locality(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=10, locality=set()))
        s.register_worker(_profile("w2", capacity=10, locality={"shard-1", "shard-2"}))
        result = s.schedule(data_keys={"shard-1", "shard-2"})
        self.assertEqual(result, "w2")


class TestScheduleHardAffinity(unittest.TestCase):
    """HARD affinity must filter non-matching workers."""

    def test_hard_affinity_excludes_non_matching(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", labels={"gpu": "true"}, load=0))
        s.register_worker(_profile("w2", labels={"gpu": "false"}, load=0))
        s.add_affinity_rule(
            AffinityRule("w1", {"gpu": "true"}, AffinityType.HARD, 0.8),
        )
        s.add_affinity_rule(
            AffinityRule("w2", {"gpu": "true"}, AffinityType.HARD, 0.8),
        )
        result = s.schedule({"gpu": "true"})
        self.assertEqual(result, "w1")

    def test_hard_affinity_no_match_returns_none(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", labels={"gpu": "false"}))
        s.add_affinity_rule(
            AffinityRule("w1", {"gpu": "true"}, AffinityType.HARD, 0.8),
        )
        self.assertIsNone(s.schedule({"gpu": "true"}))


class TestScheduleSoftAffinity(unittest.TestCase):
    """SOFT affinity prefers matching but allows non-matching."""

    def test_soft_prefers_match(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", labels={"zone": "us"}, capacity=10))
        s.register_worker(_profile("w2", labels={"zone": "eu"}, capacity=10))
        s.add_affinity_rule(
            AffinityRule("w1", {"zone": "us"}, AffinityType.SOFT, 0.8),
        )
        s.add_affinity_rule(
            AffinityRule("w2", {"zone": "us"}, AffinityType.SOFT, 0.8),
        )
        result = s.schedule({"zone": "us"})
        self.assertEqual(result, "w1")

    def test_soft_allows_non_match(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", labels={"zone": "eu"}, capacity=10))
        s.add_affinity_rule(
            AffinityRule("w1", {"zone": "us"}, AffinityType.SOFT, 0.5),
        )
        result = s.schedule({"zone": "us"})
        self.assertIsNotNone(result)


class TestSchedulePreferredAffinity(unittest.TestCase):
    """PREFERRED affinity gives a small bonus."""

    def test_preferred_bonus(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", labels={"tier": "gold"}, capacity=10))
        s.register_worker(_profile("w2", labels={"tier": "silver"}, capacity=10))
        s.add_affinity_rule(
            AffinityRule("w1", {"tier": "gold"}, AffinityType.PREFERRED, 0.5),
        )
        s.add_affinity_rule(
            AffinityRule("w2", {"tier": "gold"}, AffinityType.PREFERRED, 0.5),
        )
        result = s.schedule({"tier": "gold"})
        self.assertEqual(result, "w1")


class TestRecordPerformance(unittest.TestCase):
    """record_performance() and its effect on scheduling."""

    def test_append_score(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1"))
        s.record_performance("w1", 0.9)
        s.record_performance("w1", 0.8)
        loads = s.get_worker_load()
        self.assertIn("w1", loads)

    def test_missing_worker_raises(self) -> None:
        with self.assertRaises(KeyError):
            _sched().record_performance("ghost", 0.5)

    def test_higher_perf_improves_score(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=10, perf=[0.9, 0.95]))
        s.register_worker(_profile("w2", capacity=10, perf=[0.1, 0.2]))
        best = s.get_best_workers(1)
        self.assertEqual(best, ["w1"])


class TestGetWorkerLoad(unittest.TestCase):
    """get_worker_load() dictionary."""

    def test_empty(self) -> None:
        self.assertEqual(_sched().get_worker_load(), {})

    def test_ratio_calculation(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=4, load=2))
        self.assertAlmostEqual(s.get_worker_load()["w1"], 0.5)

    def test_zero_capacity(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=0, load=5))
        self.assertAlmostEqual(s.get_worker_load()["w1"], 0.0)


class TestRebalance(unittest.TestCase):
    """rebalance() heuristic moves."""

    def test_no_workers_empty(self) -> None:
        self.assertEqual(_sched().rebalance(), [])

    def test_single_worker_no_moves(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=10, load=8))
        self.assertEqual(s.rebalance(), [])

    def test_rebalance_moves_from_heavy_to_light(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=10, load=8))
        s.register_worker(_profile("w2", capacity=10, load=1))
        # Inject fake assignments so rebalance has something to move.
        s._assignments = {f"t{i}": "w1" for i in range(8)}
        moves = s.rebalance()
        self.assertGreater(len(moves), 0)
        self.assertEqual(moves[0][1], "w1")  # from
        self.assertEqual(moves[0][2], "w2")  # to


class TestGetBestWorkers(unittest.TestCase):
    """get_best_workers() ranking."""

    def test_returns_top_n(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1", capacity=10, load=9))
        s.register_worker(_profile("w2", capacity=10, load=0))
        s.register_worker(_profile("w3", capacity=10, load=5))
        best = s.get_best_workers(2)
        self.assertEqual(len(best), 2)
        self.assertEqual(best[0], "w2")

    def test_n_larger_than_pool(self) -> None:
        s = _sched()
        s.register_worker(_profile("w1"))
        self.assertEqual(len(s.get_best_workers(10)), 1)


class TestThreadSafety(unittest.TestCase):
    """Concurrent access must not corrupt state."""

    def test_parallel_register_and_schedule(self) -> None:
        s = _sched()
        errors: list[str] = []

        def _register(idx: int) -> None:
            try:
                s.register_worker(_profile(f"w{idx}", capacity=10))
            except (ValueError, RuntimeError) as exc:
                errors.append(str(exc))

        threads = [threading.Thread(target=_register, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)
        self.assertEqual(len(s.get_worker_load()), 20)
        self.assertIsNotNone(s.schedule())


if __name__ == "__main__":
    unittest.main()
