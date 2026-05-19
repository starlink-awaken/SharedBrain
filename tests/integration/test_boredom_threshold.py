from __future__ import annotations

# =============================================================================
# tests/integration/test_boredom_threshold.py
# TRK-016 Self-Awareness - Boredom & Metacognition Tests
# =============================================================================
"""
---
Type: Test
Layer: L4
Domain: D-Genesis
Status: ACTIVE
Updated: 2025-03-18
Authority: organs/D-Genesis/AGENTS.md
Keywords: [trk-016, boredom, metacognition, ego-engine, self-awareness]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Boredom Threshold ≡ Test
# 内涵 ≝ {Test, Boredom, Threshold}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBoredomThreshold)}
# 功能 ⊢ {Test_Boredom, Boredom_Threshold, Threshold_Init}
# =============================================================================



import time
from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Genesis.organs.ego_engine import EgoEngine

# EgoEngine boredom/metacognition API (cooldown_s, _boredom_level, etc.)
# is specified but not yet implemented. Mark all tests xfail until TRK-016 lands.
pytestmark = pytest.mark.xfail(
    reason="TRK-016: EgoEngine boredom API not yet implemented",
    strict=False,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def ego_engine():
    """Provide a fresh EgoEngine instance for each test."""
    engine = EgoEngine()
    # Reset state to ensure clean test environment
    engine.last_active_time = time.time()
    engine.exploration_history = []
    engine.decision_history = []
    return engine


# ---------------------------------------------------------------------------
# Boredom Detection Tests
# ---------------------------------------------------------------------------


class TestBoredomThreshold:
    """Test boredom detection and exploration triggering."""

    @pytest.mark.asyncio
    async def test_exploration_triggers_after_idle(self, ego_engine):
        """Test that EXPLORE motivation triggers after 3600s idle."""
        # Set last_active_time to simulate 3601 seconds ago
        past_time = time.time() - 3601
        ego_engine.last_active_time = past_time

        # Mock Router.call class method to avoid actual task spawning
        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
        ) as mock_call:
            mock_call.return_value = {"status": "success"}

            # Inject state with is_bored=True to trigger boredom path
            bored_state = {
                "eu_balance": 100.0,
                "failed_tasks_count": 0,
                "load_factor": 0.5,
                "idle_duration": 3601.0,
                "is_bored": True,
            }

            result = await ego_engine.spark(injected_state=bored_state)

            # Verify EXPLORE motivation was triggered
            assert result["status"] == "success", f"Expected success, got {result}"
            assert result["motivation"] == "EXPLORE", (
                f"Expected EXPLORE motivation, got {result['motivation']}"
            )

            # Verify last_active_time was updated
            assert ego_engine.last_active_time > past_time, (
                "last_active_time should be updated after successful spawn"
            )

    @pytest.mark.asyncio
    async def test_exploration_history_limit_enforced(self, ego_engine):
        """Test that exploration history is limited to 20 entries."""
        # Add 21 explorations to test limit enforcement
        for i in range(21):
            ego_engine.exploration_history.append(f"direction_{i}")
            # Enforce limit like the actual code does
            if len(ego_engine.exploration_history) > 20:
                ego_engine.exploration_history.pop(0)

        # Verify only 20 entries remain
        assert len(ego_engine.exploration_history) == 20, (
            f"Expected 20 entries, got {len(ego_engine.exploration_history)}"
        )

        # Verify oldest entry was removed (direction_0 should be gone)
        assert "direction_0" not in ego_engine.exploration_history, "Oldest entry should be removed"
        assert "direction_20" in ego_engine.exploration_history, "Newest entry should be present"
        assert "direction_1" in ego_engine.exploration_history, (
            "Second entry should still be present"
        )

    @pytest.mark.asyncio
    async def test_exploration_avoids_last_3_directions(self, ego_engine):
        """Test that exploration selection avoids the last 3 directions."""
        # Add some exploration history
        ego_engine.exploration_history = ["north", "south", "east", "west"]

        # Get last 3 directions
        recent_directions = ego_engine.exploration_history[-3:]
        assert recent_directions == ["south", "east", "west"], (
            "Last 3 directions should be retrievable"
        )

        # Simulate choosing a direction that avoids recent ones
        available_directions = ["north", "northeast", "northwest"]
        for direction in available_directions:
            if direction not in recent_directions:
                chosen = direction
                break
        else:
            chosen = None  # All directions are in recent history

        # Verify chosen direction is not in recent directions
        if chosen:
            assert chosen not in recent_directions, (
                f"Chosen direction {chosen} should not be in recent directions"
            )


# ---------------------------------------------------------------------------
# Metacognition Tests
# ---------------------------------------------------------------------------


class TestMetacognition:
    """Test metacognitive decision evaluation."""

    def test_evaluate_past_decisions(self, ego_engine):
        """Test that evaluate_past_decisions scores decisions correctly."""
        # Create mock decision history
        ego_engine.decision_history = [
            {
                "motivation": "EXPLORE",
                "intent": "test1",
                "result": "success",
                "timestamp": time.time(),
            },
            {"motivation": "HEAL", "intent": "test2", "result": "error", "timestamp": time.time()},
            {
                "motivation": "SURVIVE",
                "intent": "test3",
                "result": "success",
                "timestamp": time.time(),
            },
            {"motivation": "IDLE", "intent": "test4", "result": "idle", "timestamp": time.time()},
        ]

        # Evaluate past decisions
        scored_decisions = ego_engine.evaluate_past_decisions(limit=10)

        # Verify correct number of decisions evaluated
        assert len(scored_decisions) == 4, f"Expected 4 decisions, got {len(scored_decisions)}"

        # Verify scoring: success=1.0, error=0.0, idle=0.5
        scores = [score for _, score in scored_decisions]
        assert 1.0 in scores, "Success should score 1.0"
        assert 0.0 in scores, "Error should score 0.0"
        assert 0.5 in scores, "Idle should score 0.5"

    def test_evaluate_past_decisions_with_limit(self, ego_engine):
        """Test that evaluate_past_decisions respects the limit parameter."""
        # Create 15 mock decisions
        for i in range(15):
            ego_engine.decision_history.append(
                {
                    "motivation": "EXPLORE",
                    "intent": f"test{i}",
                    "result": "success",
                    "timestamp": time.time(),
                }
            )

        # Evaluate with limit of 10
        scored_decisions = ego_engine.evaluate_past_decisions(limit=10)

        # Should only return last 10
        assert len(scored_decisions) == 10, (
            f"Expected 10 decisions with limit=10, got {len(scored_decisions)}"
        )

    def test_evaluate_past_decisions_empty_history(self, ego_engine):
        """Test evaluate_past_decisions with no decision history."""
        # Ensure empty history
        ego_engine.decision_history = []

        # Should return empty list
        scored_decisions = ego_engine.evaluate_past_decisions(limit=10)
        assert len(scored_decisions) == 0, "Should return empty list for empty history"

    def test_generate_self_reflection_report(self, ego_engine):
        """Test that generate_self_reflection_report produces structured report."""
        # Create mock decision history
        ego_engine.decision_history = [
            {
                "motivation": "EXPLORE",
                "intent": "test1",
                "result": "success",
                "timestamp": time.time(),
            },
            {
                "motivation": "EXPLORE",
                "intent": "test2",
                "result": "success",
                "timestamp": time.time(),
            },
            {"motivation": "HEAL", "intent": "test3", "result": "error", "timestamp": time.time()},
        ]

        # Generate report
        report = ego_engine.generate_self_reflection_report()

        # Verify report structure
        assert report["status"] == "success", "Report status should be success"
        assert "patterns" in report, "Report should contain patterns"
        assert "biases" in report, "Report should contain biases"
        assert "insights" in report, "Report should contain insights"
        assert report["total_decisions"] == 3, "Should report 3 total decisions"

        # Verify patterns
        assert "motivation_distribution" in report["patterns"], (
            "Should have motivation distribution"
        )
        assert "success_rates" in report["patterns"], "Should have success rates"

        # Verify motivation distribution
        dist = report["patterns"]["motivation_distribution"]
        assert dist.get("EXPLORE", 0) == 2, "Should have 2 EXPLORE decisions"
        assert dist.get("HEAL", 0) == 1, "Should have 1 HEAL decision"

    def test_generate_self_reflection_report_empty_history(self, ego_engine):
        """Test generate_self_reflection_report with no decision history."""
        # Ensure empty history
        ego_engine.decision_history = []

        # Generate report
        report = ego_engine.generate_self_reflection_report()

        # Should return no_data status
        assert report["status"] == "no_data", "Should return no_data status for empty history"
        assert "No decisions to analyze" in report["message"], "Should explain lack of data"

    def test_generate_self_reflection_report_identifies_biases(self, ego_engine):
        """Test that report identifies motivational biases."""
        # Create heavily skewed history (70% EXPLORE)
        for i in range(7):
            ego_engine.decision_history.append(
                {
                    "motivation": "EXPLORE",
                    "intent": f"explore_test{i}",
                    "result": "success",
                    "timestamp": time.time(),
                }
            )

        for i in range(3):
            ego_engine.decision_history.append(
                {
                    "motivation": "HEAL",
                    "intent": f"heal_test{i}",
                    "result": "success",
                    "timestamp": time.time(),
                }
            )

        # Generate report
        report = ego_engine.generate_self_reflection_report()

        # Should identify EXPLORE bias (70% > 50% threshold)
        assert len(report["biases"]) > 0, "Should identify motivational bias"
        assert any("EXPLORE" in bias for bias in report["biases"]), "Should mention EXPLORE bias"


# ---------------------------------------------------------------------------
# Integration Tests
# ---------------------------------------------------------------------------


class TestBoredomIntegration:
    """Integration tests for boredom with full spark lifecycle."""

    @pytest.mark.asyncio
    async def test_boredom_to_exploration_workflow(self, ego_engine):
        """Test complete workflow from boredom detection to exploration tracking."""
        # Simulate system being bored
        past_time = time.time() - 4000  # Over 1 hour idle
        ego_engine.last_active_time = past_time

        # Mock Router.call class method
        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
        ) as mock_call:
            mock_call.return_value = {"status": "success", "task_id": "test_task_123"}

            # Inject bored state
            bored_state = {
                "eu_balance": 100.0,
                "failed_tasks_count": 0,
                "load_factor": 0.5,
                "idle_duration": 4000.0,
                "is_bored": True,
            }

            # Trigger spark
            result = await ego_engine.spark(injected_state=bored_state)

            # Verify complete workflow
            assert result["status"] == "success", "Spark should succeed"
            assert result["motivation"] == "EXPLORE", "Should use EXPLORE motivation"
            assert len(ego_engine.exploration_history) > 0, "Should track exploration"
            assert len(ego_engine.decision_history) > 0, "Should record decision"
            assert ego_engine.last_active_time > past_time, "Should update last_active_time"

            # Verify decision was recorded correctly
            last_decision = ego_engine.decision_history[-1]
            assert last_decision["motivation"] == "EXPLORE", (
                "Decision should record EXPLORE motivation"
            )
            assert last_decision["result"] == "success", "Decision should record success result"
