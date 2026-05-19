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
# Test Goal Task Mapper ≡ Test
# 内涵 ≝ {Test, Goal, Task, Mapper}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestGoalTaskMapper)}
# 功能 ⊢ {Test_Goal, Goal_Task, Task_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import pytest

from organs.D_Execution.organs.engine.goal_task_mapper import (
    Goal,
    GoalTaskMapper,
    TaskMapping,
)


@pytest.fixture
def mapper() -> GoalTaskMapper:
    return GoalTaskMapper()


class TestDefineGoal:
    def test_create(self, mapper: GoalTaskMapper) -> None:
        g = mapper.define_goal("Increase revenue", priority=2, tags=["biz"])
        assert isinstance(g, Goal)
        assert g.description == "Increase revenue"
        assert g.priority == 2
        assert g.tags == ["biz"]

    def test_unique_ids(self, mapper: GoalTaskMapper) -> None:
        a = mapper.define_goal("A")
        b = mapper.define_goal("B")
        assert a.goal_id != b.goal_id

    def test_default_tags_empty(self, mapper: GoalTaskMapper) -> None:
        g = mapper.define_goal("G")
        assert g.tags == []


class TestMapping:
    def test_map_and_retrieve(self, mapper: GoalTaskMapper) -> None:
        g = mapper.define_goal("G")
        mapper.map_task(g.goal_id, "t1", contribution=0.5)
        tasks = mapper.get_tasks_for_goal(g.goal_id)
        assert len(tasks) == 1
        assert isinstance(tasks[0], TaskMapping)
        assert tasks[0].contribution == 0.5

    def test_map_updates_existing(self, mapper: GoalTaskMapper) -> None:
        g = mapper.define_goal("G")
        mapper.map_task(g.goal_id, "t1", contribution=0.5)
        mapper.map_task(g.goal_id, "t1", contribution=0.8)
        tasks = mapper.get_tasks_for_goal(g.goal_id)
        assert len(tasks) == 1
        assert tasks[0].contribution == 0.8

    def test_map_unknown_goal_raises(self, mapper: GoalTaskMapper) -> None:
        with pytest.raises(KeyError):
            mapper.map_task("nope", "t1")

    def test_unmap(self, mapper: GoalTaskMapper) -> None:
        g = mapper.define_goal("G")
        mapper.map_task(g.goal_id, "t1")
        mapper.unmap_task(g.goal_id, "t1")
        assert mapper.get_tasks_for_goal(g.goal_id) == []

    def test_get_goals_for_task(self, mapper: GoalTaskMapper) -> None:
        g1 = mapper.define_goal("G1")
        g2 = mapper.define_goal("G2")
        mapper.map_task(g1.goal_id, "t1")
        mapper.map_task(g2.goal_id, "t1")
        goals = mapper.get_goals_for_task("t1")
        assert len(goals) == 2


class TestUnlinked:
    def test_unlinked_goals(self, mapper: GoalTaskMapper) -> None:
        g1 = mapper.define_goal("linked")
        g2 = mapper.define_goal("orphan")
        mapper.map_task(g1.goal_id, "t1")
        unlinked = mapper.get_unlinked_goals()
        assert len(unlinked) == 1
        assert unlinked[0].goal_id == g2.goal_id

    def test_unlinked_tasks(self, mapper: GoalTaskMapper) -> None:
        g = mapper.define_goal("G")
        mapper.map_task(g.goal_id, "t1")
        result = mapper.get_unlinked_tasks(["t1", "t2", "t3"])
        assert result == ["t2", "t3"]


class TestCoverage:
    def test_empty(self, mapper: GoalTaskMapper) -> None:
        cov = mapper.get_goal_coverage()
        assert cov["total_goals"] == 0
        assert cov["coverage_pct"] == 0.0

    def test_partial_coverage(self, mapper: GoalTaskMapper) -> None:
        g1 = mapper.define_goal("G1")
        mapper.define_goal("G2")
        mapper.map_task(g1.goal_id, "t1")
        cov = mapper.get_goal_coverage()
        assert cov["total_goals"] == 2
        assert cov["covered_goals"] == 1
        assert cov["coverage_pct"] == 50.0
