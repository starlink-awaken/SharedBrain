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
# Test Ego Task Bridge ≡ Test
# 内涵 ≝ {Test, Ego, Task, Bridge}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestEgoTaskBridge)}
# 功能 ⊢ {Test_Ego, Ego_Task, Task_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import threading

import pytest

from organs.D_Execution.organs.engine.ego_task_bridge import (
    AutonomousTask,
    EgoTaskBridge,
)


class TestProposeTask:
    def test_propose_creates_task(self) -> None:
        bridge = EgoTaskBridge()
        task = bridge.propose_task(interest="ML", description="Learn ML")
        assert isinstance(task, AutonomousTask)
        assert task.interest == "ML"
        assert task.status == "pending"
        assert task.source == "ego_engine"

    def test_propose_with_priority(self) -> None:
        bridge = EgoTaskBridge()
        task = bridge.propose_task(interest="AI", description="Study AI", priority=9)
        assert task.priority == 9

    def test_propose_budget_exceeded(self) -> None:
        bridge = EgoTaskBridge(budget_limit=5.0)
        bridge.propose_task(interest="A", description="A", estimated_cost=4.0)
        with pytest.raises(ValueError, match="Budget exceeded"):
            bridge.propose_task(interest="B", description="B", estimated_cost=3.0)

    def test_propose_queue_full(self) -> None:
        bridge = EgoTaskBridge(max_queue_size=2, budget_limit=1000.0)
        bridge.propose_task(interest="A", description="A")
        bridge.propose_task(interest="B", description="B")
        with pytest.raises(ValueError, match="Queue full"):
            bridge.propose_task(interest="C", description="C")


class TestPriorityOrdering:
    def test_priority_ordering(self) -> None:
        bridge = EgoTaskBridge()
        bridge.propose_task(interest="low", description="low", priority=1)
        bridge.propose_task(interest="high", description="high", priority=10)
        bridge.propose_task(interest="mid", description="mid", priority=5)
        t = bridge.get_next_task()
        assert t is not None
        assert t.interest == "high"

    def test_get_next_empty(self) -> None:
        bridge = EgoTaskBridge()
        assert bridge.get_next_task() is None


class TestSubmitTask:
    def test_submit_deducts_budget(self) -> None:
        bridge = EgoTaskBridge(budget_limit=50.0)
        task = bridge.propose_task(interest="X", description="X", estimated_cost=10.0)
        result = bridge.submit_task(task.task_id)
        assert result is True
        assert bridge.get_budget_remaining() == pytest.approx(40.0)

    def test_submit_nonexistent(self) -> None:
        bridge = EgoTaskBridge()
        assert bridge.submit_task("fake-id") is False

    def test_submit_marks_submitted(self) -> None:
        bridge = EgoTaskBridge()
        task = bridge.propose_task(interest="X", description="X")
        bridge.submit_task(task.task_id)
        submitted = bridge.get_submitted_tasks()
        assert len(submitted) == 1
        assert submitted[0].status == "submitted"


class TestCompleteTask:
    def test_complete_success(self) -> None:
        bridge = EgoTaskBridge()
        task = bridge.propose_task(interest="X", description="X", estimated_cost=10.0)
        bridge.submit_task(task.task_id)
        result = bridge.complete_task(task.task_id, success=True)
        assert result is True
        stats = bridge.get_stats()
        assert stats["completed"] == 1

    def test_complete_failed_refunds(self) -> None:
        bridge = EgoTaskBridge(budget_limit=100.0)
        task = bridge.propose_task(interest="X", description="X", estimated_cost=20.0)
        bridge.submit_task(task.task_id)
        assert bridge.get_budget_remaining() == pytest.approx(80.0)
        bridge.complete_task(task.task_id, success=False)
        assert bridge.get_budget_remaining() == pytest.approx(90.0)  # 50% refund

    def test_complete_nonexistent(self) -> None:
        bridge = EgoTaskBridge()
        assert bridge.complete_task("fake", success=True) is False


class TestBudget:
    def test_get_budget_remaining(self) -> None:
        bridge = EgoTaskBridge(budget_limit=50.0)
        assert bridge.get_budget_remaining() == 50.0

    def test_reset_budget(self) -> None:
        bridge = EgoTaskBridge(budget_limit=50.0)
        task = bridge.propose_task(interest="X", description="X", estimated_cost=10.0)
        bridge.submit_task(task.task_id)
        bridge.reset_budget()
        assert bridge.get_budget_remaining() == 50.0

    def test_reset_budget_new_limit(self) -> None:
        bridge = EgoTaskBridge(budget_limit=50.0)
        bridge.reset_budget(new_limit=200.0)
        assert bridge.get_budget_remaining() == 200.0


class TestExploration:
    def test_should_explore_true(self) -> None:
        bridge = EgoTaskBridge()
        assert bridge.should_explore(idle_seconds=4000.0) is True

    def test_should_explore_false(self) -> None:
        bridge = EgoTaskBridge()
        assert bridge.should_explore(idle_seconds=100.0) is False

    def test_should_explore_custom_threshold(self) -> None:
        bridge = EgoTaskBridge()
        assert bridge.should_explore(idle_seconds=500.0, boredom_threshold=300.0) is True

    def test_generate_exploration_task(self) -> None:
        bridge = EgoTaskBridge()
        task = bridge.generate_exploration_task(["ML", "Robotics", "NLP"])
        assert isinstance(task, AutonomousTask)
        assert task.interest in ("ML", "Robotics", "NLP")
        assert task.priority == 3

    def test_generate_exploration_round_robin(self) -> None:
        bridge = EgoTaskBridge(budget_limit=1000.0)
        interests = ["A", "B", "C"]
        seen = set()
        for _ in range(3):
            t = bridge.generate_exploration_task(interests)
            seen.add(t.interest)
        assert seen == {"A", "B", "C"}

    def test_generate_exploration_empty_interests(self) -> None:
        bridge = EgoTaskBridge()
        with pytest.raises(ValueError, match="No interests"):
            bridge.generate_exploration_task([])


class TestLifecycle:
    def test_full_lifecycle(self) -> None:
        bridge = EgoTaskBridge(budget_limit=100.0)
        task = bridge.propose_task(interest="AI", description="Study AI", estimated_cost=10.0)
        assert len(bridge.get_pending_tasks()) == 1
        bridge.submit_task(task.task_id)
        assert len(bridge.get_pending_tasks()) == 0
        assert len(bridge.get_submitted_tasks()) == 1
        bridge.complete_task(task.task_id, success=True)
        stats = bridge.get_stats()
        assert stats["completed"] == 1
        assert stats["budget_used"] == pytest.approx(10.0)


class TestStats:
    def test_stats_initial(self) -> None:
        bridge = EgoTaskBridge()
        stats = bridge.get_stats()
        assert stats["pending"] == 0
        assert stats["submitted"] == 0
        assert stats["completed"] == 0
        assert stats["failed"] == 0

    def test_stats_after_operations(self) -> None:
        bridge = EgoTaskBridge(budget_limit=100.0)
        t1 = bridge.propose_task(interest="A", description="A", estimated_cost=5.0)
        t2 = bridge.propose_task(interest="B", description="B", estimated_cost=5.0)
        bridge.submit_task(t1.task_id)
        bridge.submit_task(t2.task_id)
        bridge.complete_task(t1.task_id, success=True)
        bridge.complete_task(t2.task_id, success=False)
        stats = bridge.get_stats()
        assert stats["completed"] == 1
        assert stats["failed"] == 1


class TestConcurrency:
    def test_concurrent_propose_submit(self) -> None:
        bridge = EgoTaskBridge(max_queue_size=200, budget_limit=10000.0)
        errors: list[str] = []

        def propose_batch() -> None:
            try:
                for i in range(20):
                    bridge.propose_task(
                        interest=f"topic-{i}",
                        description=f"desc-{i}",
                        estimated_cost=0.5,
                    )
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=propose_batch) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert not errors
        assert len(bridge.get_pending_tasks()) == 80
