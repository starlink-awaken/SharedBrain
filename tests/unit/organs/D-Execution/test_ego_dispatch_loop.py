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
# Test Ego Dispatch Loop ≡ Test
# 内涵 ≝ {Test, Ego, Dispatch, Loop}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestEgoDispatchLoop)}
# 功能 ⊢ {Test_Ego, Ego_Dispatch, Dispatch_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---
"""Tests for EgoDispatchLoop — wiring EgoEngine → EgoTaskBridge → ExecutionScheduler."""


import threading
from dataclasses import dataclass, field
from typing import Any
from unittest.mock import MagicMock

import pytest

from organs.D_Execution.organs.engine.ego_dispatch_loop import EgoDispatchLoop


# ---------------------------------------------------------------------------
# Lightweight stub matching EgoEngine's AutonomousTask shape
# ---------------------------------------------------------------------------
@dataclass
class _StubTask:
    task_id: str
    task_type: str = "explore"
    description: str = "stub task"
    priority: float = 5.0
    source: str = "curiosity"
    created_at: float = 0.0
    status: str = "pending"
    metadata: dict[str, Any] = field(default_factory=dict)


def _make_task(
    task_id: str = "ego-1",
    priority: float = 5.0,
    source: str = "curiosity",
    task_type: str = "explore",
    description: str = "stub",
    metadata: dict[str, Any] | None = None,
) -> _StubTask:
    return _StubTask(
        task_id=task_id,
        task_type=task_type,
        description=description,
        priority=priority,
        source=source,
        metadata=metadata or {},
    )


# ---------------------------------------------------------------------------
# Fixture: wired EgoDispatchLoop with mocked collaborators
# ---------------------------------------------------------------------------
@pytest.fixture()
def wired_loop():
    ego = MagicMock(name="EgoEngine")
    bridge = MagicMock(name="EgoTaskBridge")
    scheduler = MagicMock(name="ExecutionScheduler")

    # Defaults: bridge always accepts, scheduler returns predictable IDs.
    bridge.propose_task.return_value = MagicMock(task_id="bridge-1")
    bridge.submit_task.return_value = True
    scheduler.submit_task.return_value = "TASK-AAAA0001"

    loop = EgoDispatchLoop(ego, bridge, scheduler, max_concurrent=5)
    return loop, ego, bridge, scheduler


# ---------------------------------------------------------------------------
# 1. tick() with no tasks returns empty
# ---------------------------------------------------------------------------
class TestTickEmpty:
    def test_no_tasks(self, wired_loop):
        loop, ego, _bridge, _scheduler = wired_loop
        ego.heartbeat.return_value = []
        assert loop.tick() == []

    def test_heartbeat_called(self, wired_loop):
        loop, ego, _bridge, _scheduler = wired_loop
        ego.heartbeat.return_value = []
        loop.tick()
        ego.heartbeat.assert_called_once()


# ---------------------------------------------------------------------------
# 2. tick() dispatches task through full pipeline
# ---------------------------------------------------------------------------
class TestFullPipeline:
    def test_single_task_dispatched(self, wired_loop):
        loop, ego, bridge, scheduler = wired_loop
        task = _make_task("ego-1", priority=6.0)
        ego.heartbeat.return_value = [task]
        bridge.propose_task.return_value = MagicMock(task_id="bridge-1")
        scheduler.submit_task.return_value = "TASK-00000001"

        results = loop.tick()

        assert len(results) == 1
        r = results[0]
        assert r["ego_task_id"] == "ego-1"
        assert r["scheduler_task_id"] == "TASK-00000001"
        assert r["status"] == "dispatched"
        assert r["error"] is None

    def test_bridge_propose_called(self, wired_loop):
        loop, ego, bridge, _scheduler = wired_loop
        task = _make_task("ego-1", priority=7.0, source="boredom")
        ego.heartbeat.return_value = [task]

        loop.tick()

        bridge.propose_task.assert_called_once_with(
            interest="boredom",
            description="explore: stub",
            priority=7,
            estimated_cost=1.0,
        )

    def test_scheduler_submit_called(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        task = _make_task("ego-1", priority=9.0, source="anomaly", task_type="heal")
        ego.heartbeat.return_value = [task]

        loop.tick()

        scheduler.submit_task.assert_called_once_with(
            agent_id="ego-anomaly",
            command="heal: stub",
            context={"ego_task_id": "ego-1", "source": "anomaly"},
            priority=1,  # 9.0 >= 8 → HIGH
        )

    def test_estimated_cost_from_metadata(self, wired_loop):
        loop, ego, bridge, _scheduler = wired_loop
        task = _make_task("ego-1", metadata={"estimated_cost": 3.5})
        ego.heartbeat.return_value = [task]

        loop.tick()

        assert bridge.propose_task.call_args.kwargs["estimated_cost"] == 3.5


# ---------------------------------------------------------------------------
# 3. Priority mapping (ego 0-10 → scheduler 0-4)
# ---------------------------------------------------------------------------
class TestPriorityMapping:
    @pytest.mark.parametrize(
        ("ego_priority", "expected"),
        [
            (10.0, 1),  # HIGH
            (8.0, 1),  # HIGH boundary
            (7.9, 2),  # NORMAL
            (5.0, 2),  # NORMAL boundary
            (4.9, 3),  # LOW
            (3.0, 3),  # LOW boundary
            (2.9, 4),  # IDLE
            (0.0, 4),  # IDLE
        ],
    )
    def test_map_priority(self, ego_priority, expected):
        assert EgoDispatchLoop._map_priority(ego_priority) == expected


# ---------------------------------------------------------------------------
# 4. max_concurrent limit respected
# ---------------------------------------------------------------------------
class TestMaxConcurrent:
    def test_respects_limit(self):
        ego = MagicMock()
        bridge = MagicMock()
        scheduler = MagicMock()

        bridge.propose_task.return_value = MagicMock(task_id="b")
        bridge.submit_task.return_value = True

        call_count = 0

        def _submit(**_kw):
            nonlocal call_count
            call_count += 1
            return f"TASK-{call_count:08d}"

        scheduler.submit_task.side_effect = _submit

        loop = EgoDispatchLoop(ego, bridge, scheduler, max_concurrent=2)
        tasks = [_make_task(f"ego-{i}") for i in range(5)]
        ego.heartbeat.return_value = tasks

        results = loop.tick()

        dispatched = [r for r in results if r["status"] == "dispatched"]
        assert len(dispatched) == 2

    def test_slots_freed_after_feedback(self, wired_loop):
        loop, ego, bridge, scheduler = wired_loop
        # max_concurrent=5 by default
        loop._max_concurrent = 2

        call_count = 0

        def _submit(**_kw):
            nonlocal call_count
            call_count += 1
            return f"TASK-{call_count:08d}"

        scheduler.submit_task.side_effect = _submit

        # Dispatch 2 tasks (fills slots).
        ego.heartbeat.return_value = [_make_task("ego-1"), _make_task("ego-2")]
        loop.tick()

        # Provide feedback to free a slot.
        loop.feedback("ego-1", success=True)

        # Now another tick should dispatch 1 more.
        ego.heartbeat.return_value = [_make_task("ego-3")]
        results = loop.tick()
        dispatched = [r for r in results if r["status"] == "dispatched"]
        assert len(dispatched) == 1


# ---------------------------------------------------------------------------
# 5. Duplicate task filtered
# ---------------------------------------------------------------------------
class TestDuplicateFiltering:
    def test_already_dispatched_skipped(self, wired_loop):
        loop, ego, bridge, scheduler = wired_loop
        scheduler.submit_task.return_value = "TASK-DUP"
        task = _make_task("ego-dup")
        ego.heartbeat.return_value = [task]

        # First dispatch succeeds.
        r1 = loop.tick()
        assert len(r1) == 1

        # Second tick returns same task — should be skipped.
        ego.heartbeat.return_value = [task]
        r2 = loop.tick()
        assert len(r2) == 0


# ---------------------------------------------------------------------------
# 6. Budget rejection handled gracefully
# ---------------------------------------------------------------------------
class TestBudgetRejection:
    def test_budget_exceeded(self, wired_loop):
        loop, ego, bridge, _scheduler = wired_loop
        bridge.propose_task.side_effect = ValueError("Budget exceeded")
        ego.heartbeat.return_value = [_make_task("ego-budget")]

        results = loop.tick()

        assert len(results) == 1
        assert results[0]["status"] == "budget_rejected"
        assert "Budget exceeded" in results[0]["error"]
        assert results[0]["scheduler_task_id"] is None

    def test_bridge_submit_returns_false(self, wired_loop):
        loop, ego, bridge, _scheduler = wired_loop
        bridge.submit_task.return_value = False
        ego.heartbeat.return_value = [_make_task("ego-nope")]

        results = loop.tick()

        assert results[0]["status"] == "bridge_submit_failed"


# ---------------------------------------------------------------------------
# 7. Scheduler submission failure handled
# ---------------------------------------------------------------------------
class TestSchedulerFailure:
    def test_scheduler_raises(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        scheduler.submit_task.side_effect = RuntimeError("Queue full")
        ego.heartbeat.return_value = [_make_task("ego-fail")]

        results = loop.tick()

        assert results[0]["status"] == "scheduler_error"
        assert "Queue full" in results[0]["error"]

    def test_scheduler_failure_does_not_track(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        scheduler.submit_task.side_effect = RuntimeError("boom")
        ego.heartbeat.return_value = [_make_task("ego-boom")]

        loop.tick()

        assert "ego-boom" not in loop._dispatched


# ---------------------------------------------------------------------------
# 8. dispatch_status reporting
# ---------------------------------------------------------------------------
class TestDispatchStatus:
    def test_initial_status(self, wired_loop):
        loop, *_ = wired_loop
        status = loop.get_dispatch_status()
        assert status["total_dispatched"] == 0
        assert status["active"] == 0
        assert status["max_concurrent"] == 5
        assert status["available_slots"] == 5
        assert status["feedback_count"] == 0

    def test_after_dispatch(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        scheduler.submit_task.return_value = "TASK-S1"
        ego.heartbeat.return_value = [_make_task("ego-s1")]
        loop.tick()

        status = loop.get_dispatch_status()
        assert status["total_dispatched"] == 1
        assert status["active"] == 1
        assert status["available_slots"] == 4

    def test_after_feedback(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        scheduler.submit_task.return_value = "TASK-S2"
        ego.heartbeat.return_value = [_make_task("ego-s2")]
        loop.tick()
        loop.feedback("ego-s2", success=True, output="done")

        status = loop.get_dispatch_status()
        assert status["active"] == 0
        assert status["feedback_count"] == 1


# ---------------------------------------------------------------------------
# 9. feedback records success/failure
# ---------------------------------------------------------------------------
class TestFeedback:
    def test_success_feedback(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        scheduler.submit_task.return_value = "TASK-FB1"
        ego.heartbeat.return_value = [_make_task("ego-fb1")]
        loop.tick()

        loop.feedback("ego-fb1", success=True, output="all good")

        ego.reward.assert_called_once_with("ego-fb1", True)
        assert loop._feedback_log[-1] == {
            "ego_task_id": "ego-fb1",
            "success": True,
            "output": "all good",
        }

    def test_failure_feedback(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        scheduler.submit_task.return_value = "TASK-FB2"
        ego.heartbeat.return_value = [_make_task("ego-fb2")]
        loop.tick()

        loop.feedback("ego-fb2", success=False, output="crashed")

        ego.reward.assert_called_once_with("ego-fb2", False)

    def test_reward_exception_swallowed(self, wired_loop):
        loop, ego, _bridge, scheduler = wired_loop
        ego.reward.side_effect = RuntimeError("reward broken")
        scheduler.submit_task.return_value = "TASK-FB3"
        ego.heartbeat.return_value = [_make_task("ego-fb3")]
        loop.tick()

        # Should not raise despite reward() blowing up.
        loop.feedback("ego-fb3", success=True)
        assert loop._feedback_log[-1]["success"] is True


# ---------------------------------------------------------------------------
# 10. tick() dispatches in priority order (highest ego priority first)
# ---------------------------------------------------------------------------
class TestPriorityOrdering:
    def test_highest_priority_dispatched_first(self):
        ego = MagicMock()
        bridge = MagicMock()
        scheduler = MagicMock()

        bridge.propose_task.return_value = MagicMock(task_id="b")
        bridge.submit_task.return_value = True

        submitted_ids: list[str] = []

        def _submit(*, agent_id, command, context, priority):
            submitted_ids.append(context["ego_task_id"])
            return f"TASK-{len(submitted_ids):08d}"

        scheduler.submit_task.side_effect = _submit

        loop = EgoDispatchLoop(ego, bridge, scheduler, max_concurrent=2)

        tasks = [
            _make_task("low", priority=2.0),
            _make_task("high", priority=9.0),
            _make_task("mid", priority=5.0),
        ]
        ego.heartbeat.return_value = tasks

        loop.tick()

        # With max_concurrent=2, the two highest-priority tasks dispatch first.
        assert submitted_ids == ["high", "mid"]

    def test_all_dispatched_when_slots_available(self):
        ego = MagicMock()
        bridge = MagicMock()
        scheduler = MagicMock()

        bridge.propose_task.return_value = MagicMock(task_id="b")
        bridge.submit_task.return_value = True

        submitted_ids: list[str] = []

        def _submit(*, agent_id, command, context, priority):
            submitted_ids.append(context["ego_task_id"])
            return f"TASK-{len(submitted_ids):08d}"

        scheduler.submit_task.side_effect = _submit

        loop = EgoDispatchLoop(ego, bridge, scheduler, max_concurrent=10)

        tasks = [
            _make_task("c", priority=1.0),
            _make_task("a", priority=9.0),
            _make_task("b", priority=5.0),
        ]
        ego.heartbeat.return_value = tasks

        loop.tick()

        # All dispatched, highest priority first.
        assert submitted_ids == ["a", "b", "c"]


# ---------------------------------------------------------------------------
# 11. Thread-safety smoke test
# ---------------------------------------------------------------------------
class TestThreadSafety:
    def test_concurrent_ticks(self):
        ego = MagicMock()
        bridge = MagicMock()
        scheduler = MagicMock()

        bridge.propose_task.return_value = MagicMock(task_id="b")
        bridge.submit_task.return_value = True

        counter = {"n": 0}
        counter_lock = threading.Lock()

        def _submit(**_kw):
            with counter_lock:
                counter["n"] += 1
                return f"TASK-{counter['n']:08d}"

        scheduler.submit_task.side_effect = _submit

        loop = EgoDispatchLoop(ego, bridge, scheduler, max_concurrent=100)

        def _run():
            ego_local = MagicMock()
            tasks = [_make_task(f"t-{threading.current_thread().name}-{i}") for i in range(3)]
            ego_local.heartbeat.return_value = tasks
            # Temporarily swap ego (not realistic but exercises locking).
            loop._ego = ego_local
            loop.tick()

        threads = [threading.Thread(target=_run, name=f"w{i}") for i in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)

        # At least some tasks dispatched without crash.
        assert loop.get_dispatch_status()["total_dispatched"] > 0
