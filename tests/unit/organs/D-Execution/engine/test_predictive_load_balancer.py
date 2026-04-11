# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Execution.organs.engine.predictive_load_balancer import LoadBalancer, WorkerLoad


class TestWorkerLoad:
    def test_defaults(self):
        w = WorkerLoad(worker_id="w1", current_tasks=2, capacity=10, avg_latency_ms=50.0)
        assert w.health == "healthy"

    def test_custom_health(self):
        w = WorkerLoad(worker_id="w1", current_tasks=0, capacity=5, avg_latency_ms=10.0, health="degraded")
        assert w.health == "degraded"


class TestLoadBalancer:
    def _make_lb(self) -> LoadBalancer:
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="w1", current_tasks=2, capacity=10, avg_latency_ms=50.0))
        lb.register_worker(WorkerLoad(worker_id="w2", current_tasks=8, capacity=10, avg_latency_ms=30.0))
        return lb

    def test_register_worker(self):
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="w1", current_tasks=0, capacity=5, avg_latency_ms=10.0))
        assert "w1" in lb._workers

    def test_unregister_worker(self):
        lb = self._make_lb()
        lb.unregister_worker("w1")
        assert "w1" not in lb._workers

    def test_assign_task_picks_least_loaded(self):
        lb = self._make_lb()
        assigned = lb.assign_task("task1")
        assert assigned == "w1"  # w1 has 2/10, w2 has 8/10

    def test_assign_task_no_capacity_raises(self):
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="w1", current_tasks=10, capacity=10, avg_latency_ms=50.0))
        with pytest.raises(RuntimeError):
            lb.assign_task("task1")

    def test_assign_task_skips_unhealthy(self):
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="w1", current_tasks=0, capacity=10, avg_latency_ms=10.0, health="degraded"))
        lb.register_worker(WorkerLoad(worker_id="w2", current_tasks=5, capacity=10, avg_latency_ms=50.0))
        assert lb.assign_task("task1") == "w2"

    def test_report_completion(self):
        lb = self._make_lb()
        lb.assign_task("task1")  # goes to w1
        lb.report_completion("w1", "task1", latency_ms=100.0)
        assert lb._workers["w1"].current_tasks == 2  # back to original

    def test_get_hotspots(self):
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="w1", current_tasks=2, capacity=10, avg_latency_ms=50.0))
        lb.register_worker(WorkerLoad(worker_id="w2", current_tasks=9, capacity=10, avg_latency_ms=30.0))
        hotspots = lb.get_hotspots()
        assert "w2" in hotspots  # 9/10 = 90% > 80%
        assert "w1" not in hotspots  # 2/10 = 20%

    def test_get_hotspots_empty(self):
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="w1", current_tasks=1, capacity=10, avg_latency_ms=10.0))
        assert lb.get_hotspots() == []

    def test_rebalance(self):
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="hot", current_tasks=9, capacity=10, avg_latency_ms=50.0))
        lb.register_worker(WorkerLoad(worker_id="cold", current_tasks=1, capacity=10, avg_latency_ms=10.0))
        lb._assignments["task_x"] = "hot"
        moves = lb.rebalance()
        assert len(moves) >= 1
        assert moves[0][1] == "hot"
        assert moves[0][2] == "cold"

    def test_rebalance_no_hotspots(self):
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(worker_id="w1", current_tasks=1, capacity=10, avg_latency_ms=10.0))
        assert lb.rebalance() == []

    def test_predict_capacity(self):
        lb = self._make_lb()
        predicted = lb.predict_capacity("w1", horizon_tasks=8)
        assert predicted == 1.0  # (2+8)/10

    def test_predict_capacity_missing_worker(self):
        lb = LoadBalancer()
        with pytest.raises(KeyError):
            lb.predict_capacity("missing")

    def test_assign_increments_tasks(self):
        lb = self._make_lb()
        lb.assign_task("t1")
        assert lb._workers["w1"].current_tasks == 3
