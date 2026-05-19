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
# Test M12 Ql Agent ≡ Test
# 内涵 ≝ {Test, M12, Ql, Agent}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM12QlAgent)}
# 功能 ⊢ {Test_M12, M12_Ql, Ql_Init}
# =============================================================================

"""
Tests for QLearningAgent in organs.D_Monitoring.rl_dashboard.

Prefix: test_m12_ (to avoid collisions with existing test_m10c_rl_dashboard.py)
"""


from organs.D_Monitoring.rl_dashboard import QLearningAgent, RLTrainingHistory

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fresh_agent(**kwargs) -> QLearningAgent:
    return QLearningAgent(**kwargs)


def _in_memory_history() -> RLTrainingHistory:
    """History backed by a fresh in-memory SQLite DB (using :memory: path workaround)."""
    import tempfile

    tmp = tempfile.mktemp(suffix=".db")
    h = RLTrainingHistory(db_path=tmp)
    return h


# ---------------------------------------------------------------------------
# Basic update
# ---------------------------------------------------------------------------


class TestQLearningAgentUpdate:
    def test_m12_basic_update_returns_float(self):
        agent = _fresh_agent()
        result = agent.update("s0", "go", 1.0, "s1")
        assert isinstance(result, float)

    def test_m12_update_stores_q_value(self):
        agent = _fresh_agent(alpha=1.0, gamma=0.0)
        # With alpha=1.0, gamma=0.0: new_q = 0 + 1.0*(reward + 0 - 0) = reward
        q = agent.update("s0", "go", 2.5, "s1")
        assert abs(q - 2.5) < 1e-9

    def test_m12_update_with_none_alpha_uses_self_alpha(self):
        agent = _fresh_agent(alpha=0.5, gamma=0.0)
        # alpha=None → uses self.alpha=0.5; current_q=0, max_next=0 → new_q=0+0.5*(1.0)=0.5
        q = agent.update("s0", "go", 1.0, "s1", alpha=None)
        assert abs(q - 0.5) < 1e-9

    def test_m12_update_with_explicit_alpha_overrides(self):
        agent = _fresh_agent(alpha=0.5, gamma=0.0)
        # Explicit alpha=1.0 → new_q = 0 + 1.0*1.0 = 1.0
        q = agent.update("s0", "go", 1.0, "s1", alpha=1.0)
        assert abs(q - 1.0) < 1e-9

    def test_m12_update_increments_step(self):
        agent = _fresh_agent()
        assert agent._step == 0
        agent.update("s0", "go", 0.0, "s1")
        assert agent._step == 1
        agent.update("s0", "stay", 0.0, "s0")
        assert agent._step == 2

    def test_m12_reward_zero_edge_case(self):
        agent = _fresh_agent(alpha=0.5, gamma=0.0)
        q = agent.update("s0", "noop", 0.0, "s1")
        assert q == 0.0

    def test_m12_reward_extreme_positive(self):
        agent = _fresh_agent(alpha=1.0, gamma=0.0)
        q = agent.update("s0", "go", 999.0, "s1")
        assert abs(q - 999.0) < 1e-6

    def test_m12_reward_extreme_negative(self):
        agent = _fresh_agent(alpha=1.0, gamma=0.0)
        q = agent.update("s0", "go", -999.0, "s1")
        assert abs(q - (-999.0)) < 1e-6


# ---------------------------------------------------------------------------
# Epsilon decay
# ---------------------------------------------------------------------------


class TestEpsilonDecay:
    def test_m12_epsilon_decays_each_step(self):
        agent = _fresh_agent(epsilon=0.9, epsilon_decay=0.995, epsilon_min=0.01)
        eps_before = agent.epsilon
        agent.update("s0", "go", 1.0, "s1")
        assert agent.epsilon < eps_before

    def test_m12_epsilon_never_below_min(self):
        agent = _fresh_agent(epsilon=0.01, epsilon_decay=0.5, epsilon_min=0.01)
        for _ in range(20):
            agent.update("s0", "go", 0.0, "s1")
        assert agent.epsilon >= agent.epsilon_min

    def test_m12_epsilon_matches_manual_decay(self):
        eps0 = 0.9
        decay = 0.995
        eps_min = 0.01
        agent = _fresh_agent(epsilon=eps0, epsilon_decay=decay, epsilon_min=eps_min)
        agent.update("s0", "go", 0.0, "s1")
        expected = max(eps_min, eps0 * decay)
        assert abs(agent.epsilon - expected) < 1e-12


# ---------------------------------------------------------------------------
# best_action
# ---------------------------------------------------------------------------


class TestBestAction:
    def test_m12_best_action_unseen_state_returns_none(self):
        agent = _fresh_agent()
        assert agent.best_action("unseen") is None

    def test_m12_best_action_greedy_single(self):
        agent = _fresh_agent(alpha=1.0, gamma=0.0)
        agent.update("s0", "go", 5.0, "s1")
        assert agent.best_action("s0") == "go"

    def test_m12_best_action_greedy_multiple(self):
        agent = _fresh_agent(alpha=1.0, gamma=0.0)
        agent.update("s0", "bad", -1.0, "s1")
        agent.update("s0", "good", 10.0, "s1")
        assert agent.best_action("s0") == "good"


# ---------------------------------------------------------------------------
# q_table_size
# ---------------------------------------------------------------------------


class TestQTableSize:
    def test_m12_q_table_size_starts_zero(self):
        agent = _fresh_agent()
        assert agent.q_table_size() == 0

    def test_m12_q_table_size_grows_with_unique_pairs(self):
        agent = _fresh_agent()
        agent.update("s0", "a1", 1.0, "s1")
        assert agent.q_table_size() == 1
        agent.update("s0", "a2", 1.0, "s1")
        assert agent.q_table_size() == 2
        agent.update("s1", "a1", 1.0, "s2")
        assert agent.q_table_size() == 3

    def test_m12_q_table_size_no_dup_for_repeated_pair(self):
        agent = _fresh_agent()
        agent.update("s0", "go", 1.0, "s1")
        agent.update("s0", "go", 2.0, "s1")
        assert agent.q_table_size() == 1  # same (state, action)


# ---------------------------------------------------------------------------
# with_history_tracking
# ---------------------------------------------------------------------------


class TestWithHistoryTracking:
    def test_m12_with_history_tracking_records_step(self):
        history = _in_memory_history()
        agent = QLearningAgent.with_history_tracking(history)
        agent.update("s0", "go", 1.0, "s1")
        steps = history.get_history(limit=10)
        assert len(steps) == 1
        assert steps[0].state == "s0"
        assert steps[0].action == "go"
        assert abs(steps[0].reward - 1.0) < 1e-9

    def test_m12_with_history_tracking_multiple_steps(self):
        history = _in_memory_history()
        agent = QLearningAgent.with_history_tracking(history)
        for i in range(5):
            agent.update(f"s{i}", "act", float(i), f"s{i + 1}")
        steps = history.get_history(limit=10)
        assert len(steps) == 5

    def test_m12_without_history_no_recording(self):
        """Agent without history attached should NOT error and records nothing."""
        agent = _fresh_agent()
        # Should not raise
        agent.update("s0", "go", 1.0, "s1")
        assert agent._history is None

    def test_m12_with_history_tracking_kwargs_forwarded(self):
        history = _in_memory_history()
        agent = QLearningAgent.with_history_tracking(history, alpha=0.42)
        assert abs(agent.alpha - 0.42) < 1e-9

    def test_m12_history_epsilon_recorded_correctly(self):
        history = _in_memory_history()
        agent = QLearningAgent.with_history_tracking(
            history, epsilon=0.9, epsilon_decay=0.995, epsilon_min=0.01
        )
        agent.update("s0", "go", 0.0, "s1")
        steps = history.get_history(limit=1)
        assert abs(steps[0].epsilon - agent.epsilon) < 1e-9
