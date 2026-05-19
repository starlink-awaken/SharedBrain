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
# Test M10 Rl ≡ Test
# 内涵 ≝ {Test, M10, Rl}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10Rl)}
# 功能 ⊢ {Test_M10, M10_Rl, Rl_Init}
# =============================================================================

"""Tests for RL optimizer (M10: autonomous evolution)."""


import random

import pytest

from organs.D_Execution.organs.rl_optimizer import (
    FederationRLRouter,
    QLearningAgent,
)
from organs.D_Monitoring.rl_dashboard import RLDashboard

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ACTIONS = ["local", "node_A", "node_B"]
STATE = ("inference", 10, 0)
STATE2 = ("training", 10, 1)


def fresh_agent(epsilon: float = 0.0, **kwargs) -> QLearningAgent:
    """Return a deterministic (greedy) agent for testing."""
    return QLearningAgent(actions=ACTIONS, epsilon=epsilon, **kwargs)


def fresh_router(nodes: list[str] | None = None) -> FederationRLRouter:
    return FederationRLRouter(node_ids=nodes or ["node_A", "node_B"])


# ---------------------------------------------------------------------------
# TestQLearningAgent
# ---------------------------------------------------------------------------


class TestQLearningAgent:
    def test_init_creates_empty_q_table(self):
        agent = QLearningAgent(actions=ACTIONS)
        assert agent.stats()["num_states"] == 0

    def test_choose_action_returns_valid_action(self):
        agent = QLearningAgent(actions=ACTIONS, epsilon=1.0)  # pure explore
        for _ in range(20):
            assert agent.choose_action(STATE) in ACTIONS

    def test_learn_updates_q_value(self):
        agent = fresh_agent()
        # Q is 0 before learning
        assert agent.get_q_values(STATE)["node_A"] == 0.0
        agent.learn(STATE, "node_A", reward=1.0, next_state=STATE)
        # Q(s, node_A) = 0 + 0.1*(1 + 0.9*0 - 0) = 0.1
        assert agent.get_q_values(STATE)["node_A"] == pytest.approx(0.1)

    def test_learn_negative_reward_decreases_q(self):
        agent = fresh_agent()
        agent.learn(STATE, "node_A", reward=-1.0, next_state=STATE)
        assert agent.get_q_values(STATE)["node_A"] == pytest.approx(-0.1)

    def test_epsilon_decays_after_learning(self):
        agent = QLearningAgent(actions=ACTIONS, epsilon=0.3, epsilon_decay=0.995)
        initial = agent.epsilon
        agent.learn(STATE, "node_A", reward=1.0, next_state=STATE)
        assert agent.epsilon < initial

    def test_epsilon_never_below_epsilon_min(self):
        agent = QLearningAgent(actions=ACTIONS, epsilon=0.3, epsilon_min=0.05, epsilon_decay=0.1)
        # Force many decay steps
        for _ in range(100):
            agent.learn(STATE, "node_A", reward=0.0, next_state=STATE)
        assert agent.epsilon >= agent.epsilon_min

    def test_greedy_action_selects_highest_q(self):
        agent = fresh_agent()
        # Manually bump node_B q-value
        agent._q[STATE]["node_B"] = 5.0
        agent._q[STATE]["node_A"] = 1.0
        assert agent.get_best_action(STATE) == "node_B"

    def test_stats_reports_correct_steps(self):
        agent = fresh_agent()
        assert agent.stats()["steps"] == 0
        agent.learn(STATE, "node_A", 1.0, STATE)
        agent.learn(STATE, "node_B", 0.5, STATE)
        assert agent.stats()["steps"] == 2

    def test_stats_reports_num_actions(self):
        agent = QLearningAgent(actions=["a", "b", "c", "d"])
        assert agent.stats()["num_actions"] == 4

    def test_convergence_with_consistent_rewards(self):
        """After 100 successful steps, best Q for rewarded action is highest."""
        random.seed(42)
        agent = QLearningAgent(actions=ACTIONS, epsilon=0.0, alpha=0.1, gamma=0.9)
        for _ in range(100):
            agent.learn(STATE, "node_A", reward=1.0, next_state=STATE)
            agent.learn(STATE, "node_B", reward=-1.0, next_state=STATE)

        q = agent.get_q_values(STATE)
        assert q["node_A"] > q["node_B"]
        assert q["node_A"] > q["local"]
        assert agent.get_best_action(STATE) == "node_A"

    def test_multiple_states_tracked_independently(self):
        agent = fresh_agent()
        agent.learn(STATE, "node_A", reward=1.0, next_state=STATE)
        agent.learn(STATE2, "node_B", reward=1.0, next_state=STATE2)
        assert agent.stats()["num_states"] == 2
        assert agent.get_best_action(STATE) == "node_A"
        assert agent.get_best_action(STATE2) == "node_B"

    def test_get_q_values_returns_all_actions(self):
        agent = fresh_agent()
        q = agent.get_q_values(STATE)
        assert set(q.keys()) == set(ACTIONS)

    def test_get_q_values_is_copy(self):
        """Mutating returned dict must not affect internal state."""
        agent = fresh_agent()
        q = agent.get_q_values(STATE)
        q["node_A"] = 999.0
        assert agent.get_q_values(STATE)["node_A"] == 0.0


# ---------------------------------------------------------------------------
# TestFederationRLRouter
# ---------------------------------------------------------------------------


class TestFederationRLRouter:
    def test_choose_node_returns_valid_node(self):
        router = fresh_router(["node_A", "node_B"])
        node = router.choose_node("req-1", "inference")
        assert node in ("local", "node_A", "node_B")

    def test_record_success_updates_q(self):
        router = fresh_router(["node_A"])
        # Use epsilon=0 to ensure deterministic action (patch agent)
        router._agent.epsilon = 0.0
        router._agent._q[("inference", router._agent._steps, 0)]["node_A"] = 0.5
        router.choose_node("req-1", "inference")
        steps_before = router._agent.stats()["steps"]
        router.record_success("req-1")
        assert router._agent.stats()["steps"] == steps_before + 1

    def test_record_failure_punishes_q(self):
        router = fresh_router(["node_A"])
        router._agent.epsilon = 0.0
        # force state to known value by seeding the q-table
        state = router._make_state("inference", 0)
        router._agent._q[state]["node_A"] = 2.0
        router._agent._q[state]["local"] = 0.0

        # Manually register a pending request
        with router._lock:
            router._pending["req-2"] = (state, "node_A")

        router.record_failure("req-2")
        # Q(s, node_A) should decrease from 2.0
        new_q = router._agent.get_q_values(state)["node_A"]
        assert new_q < 2.0

    def test_unknown_request_id_ignored(self):
        router = fresh_router()
        # Should not raise
        router.record_success("nonexistent-id")
        assert router.stats()["steps"] == 0

    def test_stats_includes_pending_requests(self):
        router = fresh_router()
        assert router.stats()["pending_requests"] == 0
        router.choose_node("req-pending", "training")
        assert router.stats()["pending_requests"] == 1

    def test_pending_cleared_after_outcome(self):
        router = fresh_router()
        router.choose_node("req-x", "inference")
        router.record_success("req-x")
        assert router.stats()["pending_requests"] == 0

    def test_get_q_values_returns_all_actions(self):
        router = fresh_router(["node_A", "node_B"])
        q = router.get_q_values("inference")
        assert set(q.keys()) == {"local", "node_A", "node_B"}

    def test_record_timeout_uses_timeout_reward(self):
        router = fresh_router(["node_A"])
        state = router._make_state("inference", 0)
        with router._lock:
            router._pending["req-to"] = (state, "node_A")
        q_before = router._agent.get_q_values(state)["node_A"]
        router.record_timeout("req-to")
        q_after = router._agent.get_q_values(state)["node_A"]
        # Timeout reward is -0.5, so q should move toward negative
        assert q_after < q_before + 0.01  # should not increase

    def test_routing_learns_best_node(self):
        """After many successes on node_A and failures on node_B, prefers node_A."""
        random.seed(0)
        router = FederationRLRouter(node_ids=["node_A", "node_B"])
        # Turn off exploration so we can control which action is taken
        router._agent.epsilon = 0.0
        state = router._make_state("inference", 0)

        for i in range(200):
            with router._lock:
                router._pending[f"req-{i}"] = (state, "node_A")
            router.record_success(f"req-{i}")

            with router._lock:
                router._pending[f"req-f{i}"] = (state, "node_B")
            router.record_failure(f"req-f{i}")

        q = router._agent.get_q_values(state)
        assert q["node_A"] > q["node_B"]
        assert router._agent.get_best_action(state) == "node_A"


# ---------------------------------------------------------------------------
# TestRLDashboard
# ---------------------------------------------------------------------------


class TestRLDashboard:
    def test_q_table_summary_empty(self):
        agent = fresh_agent()
        dashboard = RLDashboard(agent)
        assert dashboard.q_table_summary() == []

    def test_q_table_summary_returns_rows(self):
        agent = fresh_agent()
        agent.learn(STATE, "node_A", reward=1.0, next_state=STATE)
        dashboard = RLDashboard(agent)
        rows = dashboard.q_table_summary()
        assert len(rows) == 1
        assert rows[0]["best_action"] == "node_A"

    def test_format_report_contains_epsilon(self):
        agent = fresh_agent(epsilon=0.3)
        dashboard = RLDashboard(agent)
        report = dashboard.format_report()
        assert "Epsilon" in report
        assert "0.3" in report

    def test_format_report_contains_steps(self):
        agent = fresh_agent()
        agent.learn(STATE, "node_A", 1.0, STATE)
        dashboard = RLDashboard(agent)
        report = dashboard.format_report()
        assert "Steps: 1" in report

    def test_format_report_contains_states_discovered(self):
        agent = fresh_agent()
        agent.learn(STATE, "node_A", 1.0, STATE)
        agent.learn(STATE2, "node_B", 0.5, STATE2)
        dashboard = RLDashboard(agent)
        report = dashboard.format_report()
        assert "States discovered: 2" in report

    def test_q_table_summary_sorted_by_best_q_desc(self):
        agent = fresh_agent()
        agent.learn(STATE, "node_A", reward=2.0, next_state=STATE)
        agent.learn(STATE2, "node_A", reward=0.1, next_state=STATE2)
        dashboard = RLDashboard(agent)
        rows = dashboard.q_table_summary()
        assert rows[0]["best_q"] >= rows[-1]["best_q"]

    def test_format_report_header(self):
        agent = fresh_agent()
        dashboard = RLDashboard(agent)
        report = dashboard.format_report()
        assert "RL Optimization Dashboard" in report
