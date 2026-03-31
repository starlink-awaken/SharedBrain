# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import pytest
import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../.."))

from organs.D_Execution.organs.engine.slo_scheduler import TaskSLO, ScheduleResult, SLOScheduler


class TestTaskSLO:
    def test_defaults(self):
        slo = TaskSLO(task_id="t1", deadline_ms=1000, priority=5)
        assert slo.preemptible is False
        assert slo.priority == 5

    def test_preemptible(self):
        slo = TaskSLO(task_id="t2", deadline_ms=500, priority=1, preemptible=True)
        assert slo.preemptible is True


class TestSLOScheduler:
    def test_submit_and_schedule(self):
        sched = SLOScheduler()
        sched.submit("t1", TaskSLO(task_id="t1", deadline_ms=5000, priority=1))
        results = sched.schedule()
        assert len(results) == 1
        assert results[0].task_id == "t1"
        assert results[0].slo_met is True

    def test_schedule_ordering_by_deadline(self):
        sched = SLOScheduler()
        sched.submit("late", TaskSLO(task_id="late", deadline_ms=10000, priority=1))
        sched.submit("early", TaskSLO(task_id="early", deadline_ms=1000, priority=1))
        results = sched.schedule()
        assert results[0].task_id == "early"
        assert results[1].task_id == "late"

    def test_schedule_ordering_by_priority(self):
        sched = SLOScheduler()
        sched.submit("low", TaskSLO(task_id="low", deadline_ms=5000, priority=1))
        sched.submit("high", TaskSLO(task_id="high", deadline_ms=5000, priority=10))
        results = sched.schedule()
        assert results[0].task_id == "high"

    def test_preempt_preemptible(self):
        sched = SLOScheduler()
        sched.submit("t1", TaskSLO(task_id="t1", deadline_ms=5000, priority=1, preemptible=True))
        sched.schedule()
        assert sched.preempt("t1") is True
        assert "t1" in sched._pending

    def test_preempt_non_preemptible(self):
        sched = SLOScheduler()
        sched.submit("t1", TaskSLO(task_id="t1", deadline_ms=5000, priority=1, preemptible=False))
        sched.schedule()
        assert sched.preempt("t1") is False

    def test_preempt_missing(self):
        sched = SLOScheduler()
        assert sched.preempt("nonexistent") is False

    def test_complete(self):
        sched = SLOScheduler()
        sched.submit("t1", TaskSLO(task_id="t1", deadline_ms=999999, priority=1))
        sched.schedule()
        sched.complete("t1")
        assert len(sched._completed) == 1
        assert sched._completed[0]["task_id"] == "t1"

    def test_complete_missing_raises(self):
        sched = SLOScheduler()
        with pytest.raises(KeyError):
            sched.complete("missing")

    def test_get_metrics_empty(self):
        sched = SLOScheduler()
        m = sched.get_metrics()
        assert m["total_completed"] == 0
        assert m["slo_hit_rate"] == 0.0

    def test_get_metrics_after_completion(self):
        sched = SLOScheduler()
        sched.submit("t1", TaskSLO(task_id="t1", deadline_ms=999999, priority=1))
        sched.schedule()
        sched.complete("t1")
        m = sched.get_metrics()
        assert m["total_completed"] == 1
        assert m["slo_hit_rate"] > 0

    def test_schedule_clears_pending(self):
        sched = SLOScheduler()
        sched.submit("t1", TaskSLO(task_id="t1", deadline_ms=5000, priority=1))
        sched.schedule()
        assert len(sched._pending) == 0

    def test_slo_met_flag(self):
        sched = SLOScheduler()
        sched.submit("t1", TaskSLO(task_id="t1", deadline_ms=999999, priority=1))
        results = sched.schedule()
        assert results[0].slo_met is True
