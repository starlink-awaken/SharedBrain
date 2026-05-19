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
# Test M10c Rl Dashboard ≡ Test
# 内涵 ≝ {Test, M10c, Rl, Dashboard}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10cRlDashboard)}
# 功能 ⊢ {Test_M10c, M10c_Rl, Rl_Init}
# =============================================================================

"""
---
Type: Test
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-15
Authority: 5
Keywords: [rl, dashboard, training, history, m10c-2, pytest]
---

Tests for M10C-2: RLDashboard with SQLite training history.

Covers:
- RLTrainingHistory init, record_step, get_history, get_stats, clear
- RLDashboard.q_table_summary (backward compat)
- RLDashboard.training_stats, reward_trend, top_actions, render_text
- QLearningAgent.with_history_tracking classmethod
- SQLite persistence round-trip
"""


from pathlib import Path

import pytest

from organs.D_Execution.organs.rl_optimizer import QLearningAgent
from organs.D_Monitoring.rl_dashboard import RLDashboard, RLTrainingHistory, TrainingStep

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def tmp_db(tmp_path: Path) -> str:
    """Return a temp SQLite path that is cleaned up automatically."""
    return str(tmp_path / "test_rl.db")


@pytest.fixture
def history(tmp_db: str) -> RLTrainingHistory:
    return RLTrainingHistory(db_path=tmp_db)


@pytest.fixture
def agent() -> QLearningAgent:
    return QLearningAgent(actions=["a", "b", "c"])


@pytest.fixture
def dashboard(agent: QLearningAgent, history: RLTrainingHistory) -> RLDashboard:
    return RLDashboard(agent=agent, history=history)


def _populate(history: RLTrainingHistory, n: int = 5) -> list[TrainingStep]:
    steps = []
    for i in range(n):
        s = history.record_step(
            step=i + 1,
            state=f"state_{i % 3}",
            action=["a", "b", "c"][i % 3],
            reward=float(i) * 0.5,
            q_value=float(i) * 0.1,
            epsilon=0.3 - i * 0.01,
        )
        steps.append(s)
    return steps


# ---------------------------------------------------------------------------
# RLTrainingHistory — init
# ---------------------------------------------------------------------------


class TestRLTrainingHistoryInit:
    def test_creates_db_file(self, tmp_db: str) -> None:
        RLTrainingHistory(db_path=tmp_db)
        assert Path(tmp_db).exists()

    def test_creates_parent_dirs(self, tmp_path: Path) -> None:
        db = str(tmp_path / "nested" / "sub" / "rl.db")
        RLTrainingHistory(db_path=db)
        assert Path(db).exists()

    def test_uses_default_path_if_none(self) -> None:
        # Should not raise; use a real default path
        h = RLTrainingHistory(db_path=None)
        assert h._db_path.endswith("rl_history.db")

    def test_idempotent_init(self, tmp_db: str) -> None:
        # Creating twice with same path should be fine
        RLTrainingHistory(db_path=tmp_db)
        h2 = RLTrainingHistory(db_path=tmp_db)
        assert h2 is not None


# ---------------------------------------------------------------------------
# RLTrainingHistory — record_step
# ---------------------------------------------------------------------------


class TestRecordStep:
    def test_returns_training_step(self, history: RLTrainingHistory) -> None:
        s = history.record_step(1, "s0", "a", 1.0, 0.5, 0.3)
        assert isinstance(s, TrainingStep)

    def test_fields_preserved(self, history: RLTrainingHistory) -> None:
        s = history.record_step(42, "st_x", "act_y", -0.5, 0.75, 0.123)
        assert s.step == 42
        assert s.state == "st_x"
        assert s.action == "act_y"
        assert s.reward == -0.5
        assert s.q_value == 0.75
        assert s.epsilon == pytest.approx(0.123)

    def test_timestamp_is_iso(self, history: RLTrainingHistory) -> None:
        s = history.record_step(1, "s", "a", 0.0, 0.0, 0.3)
        assert "T" in s.timestamp  # ISO format contains 'T'

    def test_multiple_records(self, history: RLTrainingHistory) -> None:
        _populate(history, 10)
        stats = history.get_stats()
        assert stats["total_steps"] == 10


# ---------------------------------------------------------------------------
# RLTrainingHistory — get_history
# ---------------------------------------------------------------------------


class TestGetHistory:
    def test_returns_list(self, history: RLTrainingHistory) -> None:
        result = history.get_history()
        assert isinstance(result, list)

    def test_returns_training_steps(self, history: RLTrainingHistory) -> None:
        _populate(history, 3)
        result = history.get_history()
        assert all(isinstance(s, TrainingStep) for s in result)

    def test_limit_respected(self, history: RLTrainingHistory) -> None:
        _populate(history, 20)
        result = history.get_history(limit=5)
        assert len(result) <= 5

    def test_oldest_first_ordering(self, history: RLTrainingHistory) -> None:
        _populate(history, 5)
        result = history.get_history(limit=5)
        steps = [s.step for s in result]
        assert steps == sorted(steps)

    def test_empty_returns_empty_list(self, history: RLTrainingHistory) -> None:
        assert history.get_history() == []


# ---------------------------------------------------------------------------
# RLTrainingHistory — get_stats
# ---------------------------------------------------------------------------


class TestGetStats:
    def test_returns_dict_with_required_keys(self, history: RLTrainingHistory) -> None:
        stats = history.get_stats()
        assert "total_steps" in stats
        assert "avg_reward" in stats
        assert "best_reward" in stats
        assert "latest_epsilon" in stats

    def test_empty_history_gives_zero_steps(self, history: RLTrainingHistory) -> None:
        stats = history.get_stats()
        assert stats["total_steps"] == 0

    def test_total_steps_count(self, history: RLTrainingHistory) -> None:
        _populate(history, 7)
        assert history.get_stats()["total_steps"] == 7

    def test_avg_reward_computed(self, history: RLTrainingHistory) -> None:
        for i in range(4):
            history.record_step(i, "s", "a", float(i), 0.0, 0.3)
        stats = history.get_stats()
        # rewards: 0, 1, 2, 3 → avg = 1.5
        assert stats["avg_reward"] == pytest.approx(1.5, rel=1e-4)

    def test_best_reward_is_max(self, history: RLTrainingHistory) -> None:
        for i, r in enumerate([0.1, -0.5, 2.0, 1.5]):
            history.record_step(i, "s", "a", r, 0.0, 0.3)
        stats = history.get_stats()
        assert stats["best_reward"] == pytest.approx(2.0)

    def test_latest_epsilon_is_last_recorded(self, history: RLTrainingHistory) -> None:
        history.record_step(1, "s", "a", 0.0, 0.0, 0.9)
        history.record_step(2, "s", "a", 0.0, 0.0, 0.1)
        stats = history.get_stats()
        assert stats["latest_epsilon"] == pytest.approx(0.1)


# ---------------------------------------------------------------------------
# RLTrainingHistory — clear
# ---------------------------------------------------------------------------


class TestClear:
    def test_empties_history(self, history: RLTrainingHistory) -> None:
        _populate(history, 5)
        history.clear()
        assert history.get_stats()["total_steps"] == 0

    def test_get_history_after_clear_is_empty(self, history: RLTrainingHistory) -> None:
        _populate(history, 5)
        history.clear()
        assert history.get_history() == []

    def test_can_record_after_clear(self, history: RLTrainingHistory) -> None:
        _populate(history, 3)
        history.clear()
        history.record_step(1, "s", "a", 1.0, 0.5, 0.3)
        assert history.get_stats()["total_steps"] == 1


# ---------------------------------------------------------------------------
# RLDashboard — q_table_summary (backward compat)
# ---------------------------------------------------------------------------


class TestQTableSummary:
    def test_returns_list(self, dashboard: RLDashboard) -> None:
        result = dashboard.q_table_summary()
        assert isinstance(result, list)

    def test_empty_agent_returns_empty(self, dashboard: RLDashboard) -> None:
        assert dashboard.q_table_summary() == []

    def test_returns_dicts_with_required_keys(
        self, agent: QLearningAgent, dashboard: RLDashboard
    ) -> None:
        agent.learn(("s1",), "a", 1.0, ("s2",))
        rows = dashboard.q_table_summary()
        assert len(rows) > 0
        row = rows[0]
        assert "state" in row
        assert "best_action" in row
        assert "best_q" in row
        assert "worst_q" in row

    def test_sorted_by_best_q_desc(self, agent: QLearningAgent, dashboard: RLDashboard) -> None:
        agent.learn(("s1",), "a", 1.0, ("s2",))
        agent.learn(("s2",), "b", 5.0, ("s1",))
        rows = dashboard.q_table_summary(max_states=10)
        q_vals = [r["best_q"] for r in rows]
        assert q_vals == sorted(q_vals, reverse=True)


# ---------------------------------------------------------------------------
# RLDashboard — training_stats
# ---------------------------------------------------------------------------


class TestTrainingStats:
    def test_returns_dict(self, dashboard: RLDashboard) -> None:
        assert isinstance(dashboard.training_stats(), dict)

    def test_has_all_keys(self, dashboard: RLDashboard) -> None:
        stats = dashboard.training_stats()
        for key in ("total_steps", "avg_reward", "best_reward", "latest_epsilon", "q_table_size"):
            assert key in stats, f"Missing key: {key}"

    def test_q_table_size_reflects_agent(
        self, agent: QLearningAgent, dashboard: RLDashboard
    ) -> None:
        agent.learn(("x",), "a", 0.5, ("y",))
        stats = dashboard.training_stats()
        assert stats["q_table_size"] >= 1

    def test_total_steps_from_history(
        self, history: RLTrainingHistory, dashboard: RLDashboard
    ) -> None:
        _populate(history, 4)
        stats = dashboard.training_stats()
        assert stats["total_steps"] == 4


# ---------------------------------------------------------------------------
# RLDashboard — reward_trend
# ---------------------------------------------------------------------------


class TestRewardTrend:
    def test_returns_list(self, dashboard: RLDashboard) -> None:
        assert isinstance(dashboard.reward_trend(), list)

    def test_empty_history_returns_empty(self, dashboard: RLDashboard) -> None:
        assert dashboard.reward_trend() == []

    def test_returns_floats(self, history: RLTrainingHistory, dashboard: RLDashboard) -> None:
        _populate(history, 20)
        trend = dashboard.reward_trend(window=5)
        assert all(isinstance(v, float) for v in trend)

    def test_window_size_produces_correct_count(
        self, history: RLTrainingHistory, dashboard: RLDashboard
    ) -> None:
        _populate(history, 10)
        # 10 steps with window=5 → up to 2 blocks
        trend = dashboard.reward_trend(window=5)
        assert 1 <= len(trend) <= 2


# ---------------------------------------------------------------------------
# RLDashboard — top_actions
# ---------------------------------------------------------------------------


class TestTopActions:
    def test_returns_list(self, dashboard: RLDashboard) -> None:
        assert isinstance(dashboard.top_actions(), list)

    def test_empty_history_returns_empty(self, dashboard: RLDashboard) -> None:
        assert dashboard.top_actions() == []

    def test_structure_of_items(self, history: RLTrainingHistory, dashboard: RLDashboard) -> None:
        _populate(history, 9)
        items = dashboard.top_actions(n=3)
        for item in items:
            assert "action" in item
            assert "count" in item

    def test_sorted_descending_by_count(
        self, history: RLTrainingHistory, dashboard: RLDashboard
    ) -> None:
        # Record action 'a' 5 times, 'b' 2 times, 'c' 1 time
        for _ in range(5):
            history.record_step(1, "s", "a", 1.0, 0.1, 0.3)
        for _ in range(2):
            history.record_step(2, "s", "b", 0.5, 0.1, 0.3)
        history.record_step(3, "s", "c", 0.1, 0.1, 0.3)
        items = dashboard.top_actions(n=3)
        counts = [item["count"] for item in items]
        assert counts == sorted(counts, reverse=True)
        assert items[0]["action"] == "a"

    def test_n_limit_respected(self, history: RLTrainingHistory, dashboard: RLDashboard) -> None:
        _populate(history, 15)
        items = dashboard.top_actions(n=2)
        assert len(items) <= 2


# ---------------------------------------------------------------------------
# RLDashboard — render_text
# ---------------------------------------------------------------------------


class TestRenderText:
    def test_returns_string(self, dashboard: RLDashboard) -> None:
        assert isinstance(dashboard.render_text(), str)

    def test_non_empty_output(self, dashboard: RLDashboard) -> None:
        assert len(dashboard.render_text()) > 0

    def test_contains_header(self, dashboard: RLDashboard) -> None:
        text = dashboard.render_text()
        assert "RL Optimization Dashboard" in text

    def test_contains_epsilon_info(self, agent: QLearningAgent, dashboard: RLDashboard) -> None:
        text = dashboard.render_text()
        assert "Epsilon" in text or "epsilon" in text

    def test_contains_steps_info(self, dashboard: RLDashboard) -> None:
        text = dashboard.render_text()
        assert "Steps" in text or "step" in text.lower()

    def test_contains_trend_when_history_present(
        self, history: RLTrainingHistory, dashboard: RLDashboard
    ) -> None:
        _populate(history, 15)
        text = dashboard.render_text()
        assert "Trend" in text or "trend" in text.lower()

    def test_contains_top_actions_when_history_present(
        self, history: RLTrainingHistory, dashboard: RLDashboard
    ) -> None:
        _populate(history, 9)
        text = dashboard.render_text()
        assert "Action" in text or "action" in text.lower()

    def test_format_report_is_alias(self, dashboard: RLDashboard) -> None:
        assert dashboard.format_report() == dashboard.render_text()


# ---------------------------------------------------------------------------
# QLearningAgent.with_history_tracking
# ---------------------------------------------------------------------------


class TestWithHistoryTracking:
    def test_returns_tuple(self, tmp_db: str) -> None:
        result = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x", "y"])
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_first_element_is_agent(self, tmp_db: str) -> None:
        agent, _ = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x", "y"])
        assert isinstance(agent, QLearningAgent)

    def test_second_element_is_history(self, tmp_db: str) -> None:
        _, history = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x", "y"])
        assert isinstance(history, RLTrainingHistory)

    def test_learn_auto_records(self, tmp_db: str) -> None:
        agent, history = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x", "y"])
        agent.learn(("s",), "x", 1.0, ("t",))
        assert history.get_stats()["total_steps"] == 1

    def test_multiple_learn_calls_recorded(self, tmp_db: str) -> None:
        agent, history = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x", "y"])
        for i in range(5):
            agent.learn(("s",), "x", float(i), ("t",))
        assert history.get_stats()["total_steps"] == 5

    def test_recorded_action_matches(self, tmp_db: str) -> None:
        agent, history = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x", "y"])
        agent.learn(("s",), "y", 0.5, ("t",))
        steps = history.get_history(limit=1)
        assert steps[0].action == "y"

    def test_recorded_reward_matches(self, tmp_db: str) -> None:
        agent, history = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x", "y"])
        agent.learn(("s",), "x", 3.14, ("t",))
        steps = history.get_history(limit=1)
        assert steps[0].reward == pytest.approx(3.14)

    def test_kwargs_forwarded(self, tmp_db: str) -> None:
        agent, _ = QLearningAgent.with_history_tracking(db_path=tmp_db, actions=["x"], alpha=0.5)
        assert agent.alpha == pytest.approx(0.5)


# ---------------------------------------------------------------------------
# SQLite persistence round-trip
# ---------------------------------------------------------------------------


class TestSQLitePersistence:
    def test_data_survives_reconnect(self, tmp_db: str) -> None:
        """Data written to SQLite persists across separate RLTrainingHistory instances."""
        h1 = RLTrainingHistory(db_path=tmp_db)
        h1.record_step(1, "state_A", "act_A", 2.5, 0.3, 0.25)
        h1.record_step(2, "state_B", "act_B", -1.0, 0.1, 0.24)

        # New instance pointing at same file
        h2 = RLTrainingHistory(db_path=tmp_db)
        steps = h2.get_history(limit=10)
        assert len(steps) == 2
        states = {s.state for s in steps}
        assert "state_A" in states
        assert "state_B" in states

    def test_clear_persists_across_reconnect(self, tmp_db: str) -> None:
        h1 = RLTrainingHistory(db_path=tmp_db)
        h1.record_step(1, "s", "a", 1.0, 0.1, 0.3)
        h1.clear()

        h2 = RLTrainingHistory(db_path=tmp_db)
        assert h2.get_stats()["total_steps"] == 0


# ---------------------------------------------------------------------------
# Import verification
# ---------------------------------------------------------------------------


class TestImports:
    def test_import_from_organs_package(self) -> None:
        from organs.D_Monitoring.organs import (  # noqa: F401
            RLDashboard as D,
        )
        from organs.D_Monitoring.organs import (
            RLTrainingHistory as H,
        )
        from organs.D_Monitoring.organs import (
            TrainingStep as T,
        )

        assert D is RLDashboard
        assert H is RLTrainingHistory
        assert T is TrainingStep
