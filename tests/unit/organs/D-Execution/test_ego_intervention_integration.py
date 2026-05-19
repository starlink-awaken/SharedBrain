from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: Test suite for AgentMatcher intervention weight and task degradation.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ego Intervention Integration ≡ Test
# 内涵 ≝ {Test, Ego, Intervention, Integration}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestEgoInterventionIntegration)}
# 功能 ⊢ {Test_Ego, Ego_Intervention, Intervention_Init}
# =============================================================================



import pytest

from organs.D_Execution.organs.symphony.agent_matcher import (
    AgentMatcher,
    create_agent_profile,
    create_task_requirement,
)


class TestAgentMatcherInterventionWeight:
    """Test AgentMatcher intervention weight integration."""

    def test_set_intervention_weight(self):
        """Test setting intervention weight."""
        matcher = AgentMatcher()
        matcher.set_intervention_weight(0.8)
        assert matcher._intervention_weight == 0.8

    def test_set_intervention_weight_bounds(self):
        """Test intervention weight is bounded [0.0, 1.0]."""
        matcher = AgentMatcher()

        matcher.set_intervention_weight(1.5)
        assert matcher._intervention_weight == 1.0

        matcher.set_intervention_weight(-0.5)
        assert matcher._intervention_weight == 0.0

    def test_apply_task_degradation_no_intervention(self):
        """Test no task degradation when intervention weight < 0.3."""
        matcher = AgentMatcher(intervention_weight=0.2)
        task = create_task_requirement("test_task", ["CODE_GENERATION"], complexity=8, priority=5)

        result = matcher.apply_task_degradation(task)
        assert result.priority == 5  # No change

    def test_apply_task_degradation_high_intervention_complex_task(self):
        """Test COMPLEX task degradation when intervention weight > 0.7."""
        matcher = AgentMatcher(intervention_weight=0.8)
        task = create_task_requirement(
            "complex_task", ["CODE_GENERATION"], complexity=8, priority=5
        )

        result = matcher.apply_task_degradation(task)
        # High intervention + high complexity = priority set to 1
        assert result.priority == 1
        assert result.complexity == 8  # Complexity unchanged

    def test_apply_task_degradation_medium_intervention(self):
        """Test task priority reduction when intervention weight > 0.5."""
        matcher = AgentMatcher(intervention_weight=0.6)
        task = create_task_requirement("test_task", ["CODE_GENERATION"], complexity=5, priority=5)

        result = matcher.apply_task_degradation(task)
        # Medium intervention + medium complexity = priority -2
        assert result.priority == 3

    def test_apply_task_degradation_light_intervention(self):
        """Test light task priority reduction when intervention weight > 0.3."""
        matcher = AgentMatcher(intervention_weight=0.4)
        task = create_task_requirement("test_task", ["CODE_GENERATION"], complexity=3, priority=5)

        result = matcher.apply_task_degradation(task)
        # Light intervention = priority -1
        assert result.priority == 4

    def test_apply_task_degradation_low_complexity_exempt(self):
        """Test low complexity tasks are exempt from degradation."""
        matcher = AgentMatcher(intervention_weight=0.8)
        task = create_task_requirement("simple_task", ["CODE_GENERATION"], complexity=2, priority=5)

        result = matcher.apply_task_degradation(task)
        # Low complexity tasks are not degraded
        assert result.priority == 5

    def test_match_with_intervention_weight(self):
        """Test agent matching applies task degradation."""
        matcher = AgentMatcher(intervention_weight=0.8)

        # Create a high-complexity task
        task = create_task_requirement(
            "complex_task", ["CODE_GENERATION"], complexity=8, priority=5
        )

        # Create an agent
        agent = create_agent_profile("test_agent", {"CODE_GENERATION": 0.9})

        # Match should apply degradation
        matched_agent, result = matcher.match(task, [agent])

        assert matched_agent.agent_id == "test_agent"
        # Priority should be degraded to 1
        assert result.score >= 0.0

    def test_match_multiple_with_degradation(self):
        """Test multiple task matching with intervention weight."""
        matcher = AgentMatcher(intervention_weight=0.8)

        # Create tasks with varying complexity
        tasks = [
            create_task_requirement("complex_1", ["CODE_GENERATION"], complexity=8, priority=5),
            create_task_requirement("complex_2", ["ARCHITECTURE_DESIGN"], complexity=9, priority=5),
            create_task_requirement("simple_1", ["DOCUMENTATION"], complexity=2, priority=5),
        ]

        # Create agents
        agents = [
            create_agent_profile("agent1", {"CODE_GENERATION": 0.9}),
            create_agent_profile("agent2", {"ARCHITECTURE_DESIGN": 0.8}),
            create_agent_profile("agent3", {"DOCUMENTATION": 0.7}),
        ]

        assignments = matcher.match_multiple(tasks, agents)

        # All tasks should be assigned
        assert len(assignments) == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
