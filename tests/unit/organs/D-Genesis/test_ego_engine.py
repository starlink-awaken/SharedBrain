from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ego Engine ≡ Test
# 内涵 ≝ {Test, Ego, Engine}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEgoEngine)}
# 功能 ⊢ {Test_Ego, Ego_Engine, Engine_Init}
# =============================================================================



import threading
import time

import pytest

from organs.D_Genesis.organs.ego_engine import (
    AutonomousTask,
    EgoEngine,
    InterestProfile,
)

# ------------------------------------------------------------------
# Initialization
# ------------------------------------------------------------------


class TestInit:
    def test_init_defaults(self) -> None:
        engine = EgoEngine()
        assert engine.BOREDOM_THRESHOLD == 300.0
        assert engine.CURIOSITY_THRESHOLD == 0.7
        assert engine.DOPAMINE_COOLDOWN == 60.0
        assert engine.MAX_CONCURRENT_TASKS == 3
        assert engine.ENTROPY_MEMORY_THRESHOLD_MB == 512.0
        assert engine.get_dopamine_level() == 50.0

    def test_init_custom_config(self) -> None:
        cfg = {
            "boredom_threshold": 120,
            "curiosity_threshold": 0.5,
            "dopamine_cooldown": 30,
            "max_concurrent_tasks": 5,
            "entropy_memory_threshold_mb": 4096,
        }
        engine = EgoEngine(config=cfg)
        assert engine.BOREDOM_THRESHOLD == 120.0
        assert engine.CURIOSITY_THRESHOLD == 0.5
        assert engine.DOPAMINE_COOLDOWN == 30.0
        assert engine.MAX_CONCURRENT_TASKS == 5
        assert engine.ENTROPY_MEMORY_THRESHOLD_MB == 4096.0


# ------------------------------------------------------------------
# Interest management
# ------------------------------------------------------------------


class TestInterests:
    def test_register_interest(self) -> None:
        engine = EgoEngine()
        profile = engine.register_interest("quantum_computing", 0.8)
        assert isinstance(profile, InterestProfile)
        assert profile.topic == "quantum_computing"
        assert profile.score == 0.8
        assert profile.exploration_count == 0

        same = engine.register_interest("quantum_computing", 0.3)
        assert same.score == profile.score

    def test_boost_interest(self) -> None:
        engine = EgoEngine()
        engine.register_interest("rust", 0.4)
        new_score = engine.boost_interest("rust", 0.3)
        assert new_score == pytest.approx(0.7, abs=1e-9)

        capped = engine.boost_interest("rust", 0.5)
        assert capped == 1.0

    def test_boost_interest_auto_creates(self) -> None:
        engine = EgoEngine()
        score = engine.boost_interest("new_topic", 0.2)
        assert score == pytest.approx(0.7, abs=1e-9)
        top = engine.get_top_interests(1)
        assert top[0].topic == "new_topic"

    def test_decay_interests(self) -> None:
        engine = EgoEngine()
        profile = engine.register_interest("old_topic", 0.9)
        profile.last_explored = time.time() - 600
        profile.decay_rate = 0.05
        decayed = engine.decay_interests()
        assert decayed >= 1
        top = engine.get_top_interests(1)
        assert top[0].score < 0.9

    def test_get_top_interests(self) -> None:
        engine = EgoEngine()
        engine.register_interest("low", 0.2)
        engine.register_interest("mid", 0.5)
        engine.register_interest("high", 0.9)
        top = engine.get_top_interests(2)
        assert len(top) == 2
        assert top[0].topic == "high"
        assert top[1].topic == "mid"


# ------------------------------------------------------------------
# Activity / boredom
# ------------------------------------------------------------------


class TestBoredom:
    def test_record_activity_resets_boredom(self) -> None:
        engine = EgoEngine(config={"boredom_threshold": 0.05})
        engine._last_activity = time.time() - 1.0
        assert engine.is_bored()
        engine.record_activity("user_message")
        assert not engine.is_bored()

    def test_is_bored_after_threshold(self) -> None:
        engine = EgoEngine(config={"boredom_threshold": 0.01})
        engine._last_activity = time.time() - 1.0
        assert engine.is_bored()


# ------------------------------------------------------------------
# Heartbeat
# ------------------------------------------------------------------


class TestHeartbeat:
    def test_heartbeat_when_idle_generates_tasks(self) -> None:
        engine = EgoEngine(
            config={
                "boredom_threshold": 0.01,
                "entropy_memory_threshold_mb": 4096,
            }
        )
        engine._last_activity = time.time() - 1.0
        engine.register_interest("ai_safety", 0.8)
        tasks = engine.heartbeat()
        assert len(tasks) >= 1
        assert tasks[0].task_type == "optimize"
        assert tasks[0].source == "boredom"
        assert any(task.task_type == "explore" for task in tasks[1:])

    def test_heartbeat_when_active_no_tasks(self) -> None:
        engine = EgoEngine(config={"boredom_threshold": 9999})
        engine.record_activity("ping")
        tasks = engine.heartbeat()
        assert tasks == []


# ------------------------------------------------------------------
# Task generation
# ------------------------------------------------------------------


class TestTaskGeneration:
    def test_generate_exploration_task(self) -> None:
        engine = EgoEngine()
        task = engine.generate_exploration_task("llm_agents")
        assert isinstance(task, AutonomousTask)
        assert task.task_type == "explore"
        assert "llm_agents" in task.description
        assert task.status == "pending"
        assert task.metadata["topic"] == "llm_agents"

    def test_generate_healing_task(self) -> None:
        ctx = {"error": "OOM in D-Memory", "severity": 2}
        engine = EgoEngine()
        task = engine.generate_healing_task(ctx)
        assert task.task_type == "heal"
        assert task.source == "anomaly"
        assert task.priority == pytest.approx(9.0)
        assert "OOM" in task.description

    def test_generate_optimization_task(self) -> None:
        engine = EgoEngine()
        task = engine.generate_optimization_task("latency_p99", 0.25)
        assert task.task_type == "optimize"
        assert task.source == "dopamine"
        assert task.priority == 8.0
        assert task.metadata["metric"] == "latency_p99"


# ------------------------------------------------------------------
# Dopamine / reward
# ------------------------------------------------------------------


class TestDopamine:
    def test_reward_success_boosts_interest(self) -> None:
        engine = EgoEngine(config={"dopamine_cooldown": 0})
        engine.register_interest("ml_ops", 0.5)
        task = engine.generate_exploration_task("ml_ops")
        engine.reward(task.task_id, success=True, magnitude=1.0)
        profile = engine.get_top_interests(10)
        ml = [p for p in profile if p.topic == "ml_ops"][0]
        assert ml.score > 0.5
        assert engine.get_dopamine_level() > 50.0

    def test_reward_failure_reduces_interest(self) -> None:
        engine = EgoEngine(config={"dopamine_cooldown": 0})
        engine.register_interest("risky_topic", 0.6)
        task = engine.generate_exploration_task("risky_topic")
        engine.reward(task.task_id, success=False, magnitude=1.0)
        profile = engine.get_top_interests(10)
        rt = [p for p in profile if p.topic == "risky_topic"][0]
        assert rt.score < 0.6
        assert engine.get_dopamine_level() < 50.0

    def test_dopamine_level_affects_generation(self) -> None:
        engine = EgoEngine(config={"dopamine_cooldown": 0})
        engine._dopamine_level = 90.0
        engine.register_interest("high_dopa_topic", 0.5)
        task_high = engine.generate_exploration_task("high_dopa_topic")

        engine2 = EgoEngine(config={"dopamine_cooldown": 0})
        engine2._dopamine_level = 10.0
        engine2.register_interest("high_dopa_topic", 0.5)
        task_low = engine2.generate_exploration_task("high_dopa_topic")

        assert task_high.priority > task_low.priority

    def test_dopamine_cooldown(self) -> None:
        engine = EgoEngine(config={"dopamine_cooldown": 9999})
        task = engine.generate_exploration_task("cooldown_test")
        engine._last_reward_time = time.time()
        original = engine.get_dopamine_level()
        engine.reward(task.task_id, success=True)
        assert engine.get_dopamine_level() == original


# ------------------------------------------------------------------
# Task completion / queries
# ------------------------------------------------------------------


class TestTaskLifecycle:
    def test_complete_task(self) -> None:
        engine = EgoEngine()
        task = engine.generate_exploration_task("test_topic")
        result = engine.complete_task(task.task_id, success=True)
        assert result is not None
        assert result.status == "completed"

        failed_task = engine.generate_healing_task({"error": "x"})
        result2 = engine.complete_task(failed_task.task_id, success=False)
        assert result2 is not None
        assert result2.status == "failed"

    def test_complete_task_not_found(self) -> None:
        engine = EgoEngine()
        assert engine.complete_task("nonexistent", True) is None

    def test_get_pending_tasks(self) -> None:
        engine = EgoEngine()
        engine.generate_exploration_task("a")
        engine.generate_exploration_task("b")
        t3 = engine.generate_healing_task({"error": "c"})
        engine.complete_task(t3.task_id, success=True)
        pending = engine.get_pending_tasks()
        assert len(pending) == 2
        assert all(t.status == "pending" for t in pending)

    def test_max_concurrent_tasks_limit(self) -> None:
        engine = EgoEngine(config={"boredom_threshold": 0.01, "max_concurrent_tasks": 2})
        engine._last_activity = time.time() - 1.0
        engine.register_interest("t1", 0.9)
        engine.register_interest("t2", 0.8)
        engine.register_interest("t3", 0.7)
        tasks = engine.heartbeat()
        assert len(tasks) <= 2
        extra = engine.heartbeat()
        assert extra == []


# ------------------------------------------------------------------
# State snapshot
# ------------------------------------------------------------------


class TestState:
    def test_get_state_snapshot(self) -> None:
        engine = EgoEngine()
        engine.register_interest("snap", 0.6)
        engine.generate_exploration_task("snap")
        state = engine.get_state()
        assert "dopamine_level" in state
        assert "is_bored" in state
        assert state["interest_count"] == 1
        assert state["task_count"] == 1
        assert state["pending_tasks"] == 1
        assert isinstance(state["top_interests"], list)


# ------------------------------------------------------------------
# Thread safety
# ------------------------------------------------------------------


class TestThreadSafety:
    def test_thread_safety(self) -> None:
        engine = EgoEngine(config={"dopamine_cooldown": 0})
        errors: list[Exception] = []

        def worker(idx: int) -> None:
            try:
                topic = f"thread_{idx}"
                engine.register_interest(topic, 0.5)
                engine.boost_interest(topic, 0.1)
                task = engine.generate_exploration_task(topic)
                engine.record_activity(f"work_{idx}")
                engine.reward(task.task_id, success=(idx % 2 == 0))
                engine.complete_task(task.task_id, success=True)
                engine.get_state()
                engine.get_pending_tasks()
                engine.is_bored()
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert errors == [], f"Thread errors: {errors}"
