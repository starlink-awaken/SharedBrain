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
# Test Task Dependency Dag ≡ Test
# 内涵 ≝ {Test, Task, Dependency, Dag}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskDependencyDag)}
# 功能 ⊢ {Test_Task, Task_Dependency, Dependency_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import pytest

from organs.D_Execution.organs.engine.task_dependency_dag import TaskDAG, TaskNode


class TestTaskNode:
    def test_defaults(self):
        node = TaskNode(task_id="t1", name="Task 1")
        assert node.status == "pending"
        assert node.priority == 0
        assert node.dependencies == []
        assert node.metadata == {}

    def test_custom_fields(self):
        node = TaskNode(task_id="t2", name="Task 2", priority=5, dependencies=["t1"], metadata={"key": "val"})
        assert node.priority == 5
        assert node.dependencies == ["t1"]
        assert node.metadata["key"] == "val"


class TestTaskDAG:
    def _make_dag(self) -> TaskDAG:
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="a", name="A"))
        dag.add_task(TaskNode(task_id="b", name="B"))
        dag.add_task(TaskNode(task_id="c", name="C"))
        dag.add_dependency("b", "a")
        dag.add_dependency("c", "b")
        return dag

    def test_add_task(self):
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="x", name="X"))
        assert "x" in dag._nodes

    def test_add_dependency(self):
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="a", name="A"))
        dag.add_task(TaskNode(task_id="b", name="B"))
        dag.add_dependency("b", "a")
        assert "a" in dag._edges["b"]

    def test_add_dependency_missing_task(self):
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="a", name="A"))
        with pytest.raises(KeyError):
            dag.add_dependency("missing", "a")

    def test_add_dependency_missing_dep(self):
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="a", name="A"))
        with pytest.raises(KeyError):
            dag.add_dependency("a", "missing")

    def test_execution_order_linear(self):
        dag = self._make_dag()
        order = dag.get_execution_order()
        assert order.index("a") < order.index("b")
        assert order.index("b") < order.index("c")

    def test_get_ready_tasks_initial(self):
        dag = self._make_dag()
        ready = dag.get_ready_tasks()
        assert ready == ["a"]

    def test_get_ready_tasks_after_complete(self):
        dag = self._make_dag()
        dag.mark_complete("a")
        ready = dag.get_ready_tasks()
        assert "b" in ready

    def test_mark_complete(self):
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="a", name="A"))
        dag.mark_complete("a")
        assert dag._nodes["a"].status == "done"

    def test_mark_failed(self):
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="a", name="A"))
        dag.mark_failed("a")
        assert dag._nodes["a"].status == "failed"

    def test_detect_cycles_no_cycle(self):
        dag = self._make_dag()
        assert dag.detect_cycles() == []

    def test_get_critical_path(self):
        dag = self._make_dag()
        path = dag.get_critical_path()
        assert len(path) == 3
        assert path[0] == "a"
        assert path[-1] == "c"

    def test_get_blocked_tasks(self):
        dag = self._make_dag()
        dag.mark_failed("a")
        blocked = dag.get_blocked_tasks()
        assert "b" in blocked

    def test_get_blocked_tasks_none(self):
        dag = self._make_dag()
        blocked = dag.get_blocked_tasks()
        assert blocked == []

    def test_mark_complete_missing_raises(self):
        dag = TaskDAG()
        with pytest.raises(KeyError):
            dag.mark_complete("missing")

    def test_empty_dag(self):
        dag = TaskDAG()
        assert dag.get_execution_order() == []
        assert dag.get_ready_tasks() == []
        assert dag.get_critical_path() == []
        assert dag.get_blocked_tasks() == []
