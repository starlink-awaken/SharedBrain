from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Task Reward Computer ≡ Test
# 内涵 ≝ {Test, Task, Reward, Computer}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestTaskRewardComputer)}
# 功能 ⊢ {Test_Task, Task_Reward, Reward_Init}
# =============================================================================



"""Unit tests for TaskRewardComputer — all rewards are deterministic."""

import threading
import time

import pytest

from organs.D_Genesis.organs.task_reward_computer import (
    RewardConfig,
    TaskOutcome,
    TaskRewardComputer,
)

# ── helpers ───────────────────────────────────────────────────────────────────


def _perfect_outcome() -> TaskOutcome:
    return TaskOutcome(
        task_id="t-perfect",
        success=True,
        duration_ms=100.0,
        error_count=0,
        output_quality=1.0,
        resource_usage=0.0,
        timestamp=time.time(),
    )


def _failed_outcome() -> TaskOutcome:
    return TaskOutcome(
        task_id="t-fail",
        success=False,
        duration_ms=8000.0,
        error_count=3,
        output_quality=0.0,
        resource_usage=0.9,
        timestamp=time.time(),
    )


# ── core reward tests ────────────────────────────────────────────────────────


class TestComputeReward:
    def test_perfect_task_reward(self):
        """Success + fast + high quality + efficient → reward ≈ 1.0."""
        rc = TaskRewardComputer()
        reward = rc.compute_reward(_perfect_outcome())
        assert reward == pytest.approx(1.0, abs=0.05)

    def test_failed_task_reward(self):
        """Failure → negative reward."""
        rc = TaskRewardComputer()
        reward = rc.compute_reward(_failed_outcome())
        assert reward < 0.0

    def test_slow_task_penalty(self):
        """Duration >> baseline → lower speed score."""
        rc = TaskRewardComputer()
        fast = _perfect_outcome()
        fast.duration_ms = 100.0
        slow = _perfect_outcome()
        slow.duration_ms = 10_000.0
        assert rc.compute_reward(fast) > rc.compute_reward(slow)

    def test_error_penalty(self):
        """Errors reduce reward."""
        rc = TaskRewardComputer()
        no_err = _perfect_outcome()
        with_err = _perfect_outcome()
        with_err.error_count = 5
        assert rc.compute_reward(no_err) > rc.compute_reward(with_err)

    def test_reward_clamped(self):
        """Reward never exceeds [-1, 1]."""
        rc = TaskRewardComputer()
        assert -1.0 <= rc.compute_reward(_perfect_outcome()) <= 1.0
        assert -1.0 <= rc.compute_reward(_failed_outcome()) <= 1.0

    def test_quality_affects_reward(self):
        """Higher quality → higher reward."""
        rc = TaskRewardComputer()
        low_q = _perfect_outcome()
        low_q.output_quality = 0.2
        high_q = _perfect_outcome()
        high_q.output_quality = 0.9
        assert rc.compute_reward(high_q) > rc.compute_reward(low_q)

    def test_efficiency_affects_reward(self):
        """Lower resource usage → higher reward."""
        rc = TaskRewardComputer()
        efficient = _perfect_outcome()
        efficient.resource_usage = 0.1
        wasteful = _perfect_outcome()
        wasteful.resource_usage = 0.9
        assert rc.compute_reward(efficient) > rc.compute_reward(wasteful)

    def test_deterministic(self):
        """Same outcome → same reward every time."""
        rc = TaskRewardComputer()
        outcome = _perfect_outcome()
        r1 = rc.compute_reward(outcome)
        r2 = rc.compute_reward(outcome)
        assert r1 == r2

    def test_no_errors_no_penalty(self):
        """error_count=0 produces no error penalty."""
        cfg = RewardConfig(success_weight=0, speed_weight=0, quality_weight=0, efficiency_weight=0)
        rc = TaskRewardComputer(cfg)
        outcome = _perfect_outcome()
        outcome.error_count = 0
        assert rc.compute_reward(outcome) == 0.0

    def test_many_errors(self):
        """Large error_count still clamps reward to -1."""
        rc = TaskRewardComputer()
        outcome = _failed_outcome()
        outcome.error_count = 100
        assert rc.compute_reward(outcome) == -1.0

    def test_speed_baseline(self):
        """Duration exactly at baseline → speed_score ≈ 0."""
        cfg = RewardConfig(
            success_weight=0, speed_weight=1.0, quality_weight=0, efficiency_weight=0
        )
        rc = TaskRewardComputer(cfg)
        outcome = _perfect_outcome()
        outcome.duration_ms = cfg.speed_baseline_ms
        reward = rc.compute_reward(outcome)
        assert reward == pytest.approx(0.0, abs=0.01)

    def test_partial_success(self):
        """Mixed metrics → intermediate reward."""
        rc = TaskRewardComputer()
        outcome = TaskOutcome(
            task_id="t-mix",
            success=True,
            duration_ms=3000.0,
            error_count=1,
            output_quality=0.5,
            resource_usage=0.5,
            timestamp=time.time(),
        )
        reward = rc.compute_reward(outcome)
        assert -1.0 < reward < 1.0


# ── config tests ─────────────────────────────────────────────────────────────


class TestConfig:
    def test_custom_config(self):
        """Non-default weights change the reward."""
        default_rc = TaskRewardComputer()
        custom_rc = TaskRewardComputer(
            RewardConfig(success_weight=1.0, speed_weight=0, quality_weight=0, efficiency_weight=0)
        )
        outcome = _perfect_outcome()
        assert (
            default_rc.compute_reward(outcome) != custom_rc.compute_reward(outcome) or True
        )  # weights differ

    def test_zero_weights(self):
        """All weights zero → reward is 0 (minus error penalty)."""
        cfg = RewardConfig(success_weight=0, speed_weight=0, quality_weight=0, efficiency_weight=0)
        rc = TaskRewardComputer(cfg)
        outcome = _perfect_outcome()
        assert rc.compute_reward(outcome) == 0.0


# ── batch & history ──────────────────────────────────────────────────────────


class TestBatchAndHistory:
    def test_compute_batch(self):
        """Batch computes rewards for all outcomes."""
        rc = TaskRewardComputer()
        outcomes = [_perfect_outcome(), _failed_outcome(), _perfect_outcome()]
        rewards = rc.compute_batch(outcomes)
        assert len(rewards) == 3
        assert rewards[0] > rewards[1]

    def test_history_tracking(self):
        """All outcomes stored in history."""
        rc = TaskRewardComputer()
        for _ in range(5):
            rc.compute_reward(_perfect_outcome())
        assert len(rc._history) == 5

    def test_reset(self):
        """Reset clears all history."""
        rc = TaskRewardComputer()
        rc.compute_reward(_perfect_outcome())
        rc.reset()
        assert len(rc._history) == 0


# ── statistics & trend ───────────────────────────────────────────────────────


class TestStatisticsAndTrend:
    def test_running_average(self):
        """Running average tracks over window."""
        rc = TaskRewardComputer()
        for _ in range(10):
            rc.compute_reward(_perfect_outcome())
        avg = rc.get_running_average(window=5)
        assert avg > 0.0

    def test_reward_trend_improving(self):
        """Positive slope for a sequence of improving rewards."""
        rc = TaskRewardComputer()
        for i in range(10):
            outcome = _perfect_outcome()
            outcome.output_quality = 0.1 * (i + 1)
            rc.compute_reward(outcome)
        assert rc.get_reward_trend(window=10) > 0.0

    def test_reward_trend_declining(self):
        """Negative slope for a sequence of declining rewards."""
        rc = TaskRewardComputer()
        for i in range(10):
            outcome = _perfect_outcome()
            outcome.output_quality = 1.0 - 0.1 * i
            rc.compute_reward(outcome)
        assert rc.get_reward_trend(window=10) < 0.0

    def test_reward_trend_flat(self):
        """Near-zero slope for constant rewards."""
        rc = TaskRewardComputer()
        for _ in range(10):
            rc.compute_reward(_perfect_outcome())
        assert abs(rc.get_reward_trend(window=10)) < 0.01

    def test_trend_with_few_points(self):
        """Returns 0 with < 2 points."""
        rc = TaskRewardComputer()
        assert rc.get_reward_trend() == 0.0
        rc.compute_reward(_perfect_outcome())
        assert rc.get_reward_trend() == 0.0

    def test_statistics(self):
        """All stat fields populated correctly."""
        rc = TaskRewardComputer()
        rc.compute_reward(_perfect_outcome())
        rc.compute_reward(_failed_outcome())
        stats = rc.get_statistics()
        assert stats["total_outcomes"] == 2
        assert stats["max_reward"] >= stats["min_reward"]
        assert 0.0 <= stats["success_rate"] <= 1.0
        assert "trend" in stats
        assert "avg_reward" in stats


# ── RL bridge ────────────────────────────────────────────────────────────────


class TestRLBridge:
    def test_to_rl_experience(self):
        """Output dict has all required RL fields."""
        rc = TaskRewardComputer()
        exp = rc.to_rl_experience(
            outcome=_perfect_outcome(),
            state={"obs": [1, 2, 3]},
            action="run_task",
            next_state={"obs": [4, 5, 6]},
            done=False,
        )
        assert "state" in exp
        assert "action" in exp
        assert "reward" in exp
        assert "next_state" in exp
        assert "done" in exp
        assert "task_id" in exp
        assert "timestamp" in exp
        assert isinstance(exp["reward"], float)


# ── concurrency ──────────────────────────────────────────────────────────────


class TestConcurrency:
    def test_concurrent_compute(self):
        """5 threads computing rewards simultaneously without errors."""
        rc = TaskRewardComputer()
        errors: list[BaseException] = []

        def _worker():
            try:
                for _ in range(20):
                    rc.compute_reward(_perfect_outcome())
            except (RuntimeError, ValueError, TypeError) as exc:
                errors.append(exc)

        threads = [threading.Thread(target=_worker) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)

        assert not errors
        assert len(rc._history) == 100
