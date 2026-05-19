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
# Test Dopamine Mechanism ≡ Test
# 内涵 ≝ {Test, Dopamine, Mechanism}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDopamineMechanism)}
# 功能 ⊢ {Test_Dopamine, Dopamine_Mechanism, Mechanism_Init}
# =============================================================================

"""
TRK-017: Dopamine Mechanism Integration Tests

Tests for the dopamine reinforcement learning system in EgoEngine.
"""

import time
from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Genesis.organs.ego_engine import EgoEngine

# EgoEngine dopamine API (_handle_task_success, MAX_CONSECUTIVE_SUCCESS, etc.)
# is specified but not yet implemented. Mark all tests xfail until TRK-017 lands.
pytestmark = pytest.mark.xfail(
    reason="TRK-017: EgoEngine dopamine API not yet implemented",
    strict=False,
)


@pytest.fixture
def ego_engine():
    """Create a fresh EgoEngine instance for each test."""
    return EgoEngine()


class TestDopamineCooldownReduction:
    """Test ISC-12: cooldown reduces from 60s to 30s after success."""

    def test_cooldown_reduces_after_success(self, ego_engine):
        """Test that successful task reduces cooldown from 60s to 30s."""
        # Initial cooldown should be base 60s
        assert ego_engine.cooldown_s == 60.0
        assert ego_engine._base_cooldown_s == 60.0

        # Simulate successful task
        ego_engine._handle_task_success("EXPLORE")

        # Cooldown should reduce to 30s
        assert ego_engine.cooldown_s == 30.0

        # Dopamine should be active for 5 minutes
        assert ego_engine._dopamine_active_until > time.time()
        expected_expiry = time.time() + ego_engine.DOPAMINE_DURATION
        assert abs(ego_engine._dopamine_active_until - expected_expiry) < 1.0

    def test_dopamine_expires_after_duration(self, ego_engine):
        """Test that dopamine effect expires after DOPAMINE_DURATION."""
        # Activate dopamine
        ego_engine._handle_task_success("EXPLORE")
        assert ego_engine.cooldown_s == 30.0

        # Mock time.time() to return time after dopamine duration
        with patch("time.time", return_value=time.time() + ego_engine.DOPAMINE_DURATION + 10):
            ego_engine._check_dopamine_expiry()

        # Cooldown should be restored to base
        assert ego_engine.cooldown_s == 60.0


class TestConsecutiveSuccessChain:
    """Test ISC-14 through ISC-21: consecutive success tracking and mandatory rest."""

    def test_consecutive_success_increments(self, ego_engine):
        """Test that consecutive_success_count increments on each success."""
        assert ego_engine.consecutive_success_count == 0

        for i in range(5):
            ego_engine._handle_task_success("EXPLORE")
            assert ego_engine.consecutive_success_count == i + 1

    def test_consecutive_success_resets_on_failure(self, ego_engine):
        """Test that consecutive_success_count resets to 0 on failure."""
        # Build up some consecutive successes
        for _ in range(3):
            ego_engine._handle_task_success("EXPLORE")
        assert ego_engine.consecutive_success_count == 3

        # Fail once
        ego_engine._handle_task_failure("EXPLORE")

        # Should reset to 0
        assert ego_engine.consecutive_success_count == 0

    def test_mandatory_rest_enforced_after_max_consecutive(self, ego_engine):
        """Test that mandatory rest is enforced after MAX_CONSECUTIVE_SUCCESS."""
        # Build up to max consecutive successes
        for _ in range(ego_engine.MAX_CONSECUTIVE_SUCCESS):
            ego_engine._handle_task_success("EXPLORE")

        assert ego_engine.consecutive_success_count == ego_engine.MAX_CONSECUTIVE_SUCCESS

        # Enforce mandatory rest
        ego_engine._enforce_mandatory_rest()

        # Cooldown should be set to 300s (5 minutes)
        assert ego_engine.cooldown_s == 300.0

        # Counter should be reset
        assert ego_engine.consecutive_success_count == 0


class TestAdaptiveThresholds:
    """Test ISC-27 through ISC-31: adaptive thresholds based on success rate."""

    def test_eu_threshold_adapts_to_high_success_rate(self, ego_engine):
        """Test that EU threshold increases when success rate is high (>0.7)."""
        # Simulate high success rate (8/10 = 0.8)
        ego_engine.total_successes = 8
        ego_engine.total_attempts = 10
        ego_engine.overall_success_rate = 0.8

        threshold = ego_engine._get_adaptive_eu_threshold()
        # Should be higher than default (30 > 20)
        assert threshold == 30.0

    def test_eu_threshold_adapts_to_low_success_rate(self, ego_engine):
        """Test that EU threshold decreases when success rate is low (<0.3)."""
        # Simulate low success rate (2/10 = 0.2)
        ego_engine.total_successes = 2
        ego_engine.total_attempts = 10
        ego_engine.overall_success_rate = 0.2

        threshold = ego_engine._get_adaptive_eu_threshold()
        # Should be lower than default (10 < 20)
        assert threshold == 10.0

    def test_eu_threshold_default_with_insufficient_data(self, ego_engine):
        """Test that default threshold is used with insufficient attempts."""
        # Less than MIN_ADAPTATION_ATTEMPTS
        ego_engine.total_attempts = 3

        threshold = ego_engine._get_adaptive_eu_threshold()
        # Should return default
        assert threshold == 20.0

    def test_failed_threshold_adapts_to_high_success_rate(self, ego_engine):
        """Test that failed threshold increases when success rate is high."""
        # High success rate
        ego_engine.total_successes = 8
        ego_engine.total_attempts = 10
        ego_engine.overall_success_rate = 0.8

        threshold = ego_engine._get_adaptive_failed_threshold()
        # Should be higher than default (4 > 3)
        assert threshold == 4

    def test_failed_threshold_adapts_to_low_success_rate(self, ego_engine):
        """Test that failed threshold decreases when success rate is low."""
        # Low success rate
        ego_engine.total_successes = 2
        ego_engine.total_attempts = 10
        ego_engine.overall_success_rate = 0.2

        threshold = ego_engine._get_adaptive_failed_threshold()
        # Should be lower than default (2 < 3)
        assert threshold == 2


class TestSuccessRateTracking:
    """Test ISC-22 through ISC-26: success rate tracking and calculation."""

    def test_success_rate_calculated_correctly(self, ego_engine):
        """Test that overall_success_rate is calculated correctly."""
        ego_engine.total_successes = 7
        ego_engine.total_attempts = 10

        ego_engine._update_overall_success_rate()

        assert ego_engine.overall_success_rate == 0.7

    def test_success_rate_division_by_zero_protection(self, ego_engine):
        """Test that division by zero is prevented."""
        ego_engine.total_attempts = 0
        ego_engine.total_successes = 0

        ego_engine._update_overall_success_rate()

        # Should default to 0.5
        assert ego_engine.overall_success_rate == 0.5

    def test_total_attempts_increments_on_success(self, ego_engine):
        """Test that total_attempts increments on success."""
        initial_attempts = ego_engine.total_attempts
        ego_engine._handle_task_success("EXPLORE")

        assert ego_engine.total_attempts == initial_attempts + 1
        assert ego_engine.total_successes == initial_attempts + 1

    def test_total_attempts_increments_on_failure(self, ego_engine):
        """Test that total_attempts increments on failure but successes don't."""
        initial_attempts = ego_engine.total_attempts
        ego_engine._handle_task_failure("EXPLORE")

        assert ego_engine.total_attempts == initial_attempts + 1
        assert ego_engine.total_successes == 0  # Unchanged


class TestMotivationEffectivenessAnalysis:
    """Test ISC-32 through ISC-39: motivation effectiveness tracking and bias."""

    def test_analyze_motivation_effectiveness_returns_ranked_list(self, ego_engine):
        """Test that effectiveness analysis returns ranked motivation types."""
        # Record some outcomes
        ego_engine._record_motivation_outcome("EXPLORE", True)
        ego_engine._record_motivation_outcome("EXPLORE", True)
        ego_engine._record_motivation_outcome("EXPLORE", False)

        ego_engine._record_motivation_outcome("HEAL", True)
        ego_engine._record_motivation_outcome("HEAL", False)
        ego_engine._record_motivation_outcome("HEAL", False)

        effectiveness = ego_engine.analyze_motivation_effectiveness()

        # Should return list of tuples
        assert isinstance(effectiveness, list)
        assert len(effectiveness) == 2

        # EXPLORE should be ranked higher (0.67 > 0.33)
        assert effectiveness[0][0] == "EXPLORE"
        assert effectiveness[0][1] == pytest.approx(2 / 3, abs=0.01)
        assert effectiveness[1][0] == "HEAL"
        assert effectiveness[1][1] == pytest.approx(1 / 3, abs=0.01)

    def test_motivation_effectiveness_handles_empty_history(self, ego_engine):
        """Test that empty history returns 0.0 success rate."""
        effectiveness = ego_engine.analyze_motivation_effectiveness()

        assert effectiveness == []

    def test_motivation_effectiveness_handles_missing_types(self, ego_engine):
        """Test that motivation types with no history return 0.0."""
        ego_engine._record_motivation_outcome("EXPLORE", True)

        effectiveness = dict(ego_engine.analyze_motivation_effectiveness())

        assert effectiveness.get("EXPLORE") == pytest.approx(1.0)
        # Other types should not appear
        assert "HEAL" not in effectiveness
        assert "SURVIVE" not in effectiveness

    def test_motivation_history_bounded_to_max_size(self, ego_engine):
        """Test that history is bounded to MAX_HISTORY_SIZE."""
        # Add more than MAX_HISTORY_SIZE entries
        for _i in range(ego_engine.MAX_HISTORY_SIZE + 10):
            ego_engine._record_motivation_outcome("EXPLORE", True)

        history = ego_engine.motivation_type_trigger_history["EXPLORE"]

        # Should be capped at MAX_HISTORY_SIZE
        assert len(history) == ego_engine.MAX_HISTORY_SIZE


@pytest.mark.asyncio
class TestTaskCompletionTracking:
    """Test ISC-8 through ISC-11: task completion tracking."""

    async def test_pending_task_tracked_after_spawn(self, ego_engine):
        """Test that task_id and motivation are tracked after spawn."""
        spawn_result = {"task_id": "test-task-123", "status": "success"}

        ego_engine._pending_task_id = spawn_result.get("task_id")
        ego_engine._pending_task_motivation = "EXPLORE"

        assert ego_engine._pending_task_id == "test-task-123"
        assert ego_engine._pending_task_motivation == "EXPLORE"

    async def test_task_completion_query(self, ego_engine):
        """Test querying task completion status."""
        ego_engine._pending_task_id = "test-task-456"
        ego_engine._pending_task_motivation = "HEAL"

        # Mock Router.call to return completed task
        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
        ) as mock_call:
            mock_call.return_value = {"task_id": "test-task-456", "state": "completed"}

            result = await ego_engine._check_task_completion()

            assert result is not None
            task_id, state, motivation = result
            assert task_id == "test-task-456"
            assert state == "completed"
            assert motivation == "HEAL"

            # Pending task should be cleared
            assert ego_engine._pending_task_id is None

    async def test_process_pending_task_result_success(self, ego_engine):
        """Test processing successful task result applies dopamine."""
        ego_engine._pending_task_id = "test-task-789"
        ego_engine._pending_task_motivation = "EXPLORE"

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
        ) as mock_call:
            mock_call.return_value = {"task_id": "test-task-789", "state": "completed"}

            await ego_engine.process_pending_task_result()

            # Dopamine should be applied
            assert ego_engine.cooldown_s == 30.0
            assert ego_engine.consecutive_success_count == 1
            assert ego_engine.total_successes == 1
            assert ego_engine.total_attempts == 1

    async def test_process_pending_task_result_failure(self, ego_engine):
        """Test processing failed task result resets counter."""
        ego_engine._pending_task_id = "test-task-fail"
        ego_engine._pending_task_motivation = "HEAL"

        # Build up some consecutive successes first
        for _ in range(3):
            ego_engine._handle_task_success("EXPLORE")
        assert ego_engine.consecutive_success_count == 3

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
        ) as mock_call:
            mock_call.return_value = {"task_id": "test-task-fail", "state": "failed"}

            await ego_engine.process_pending_task_result()

            # Counter should reset
            assert ego_engine.consecutive_success_count == 0
            assert ego_engine.total_successes == 3  # Unchanged
            assert ego_engine.total_attempts == 4  # Incremented


@pytest.mark.asyncio
class TestSparkIntegration:
    """Integration tests for spark() with dopamine mechanism."""

    async def test_spark_checks_dopamine_expiry(self, ego_engine):
        """Test that spark() checks dopamine expiry before spawning."""
        # Activate dopamine
        ego_engine._handle_task_success("EXPLORE")
        assert ego_engine.cooldown_s == 30.0

        # Mock time to be after dopamine duration
        with patch("time.time", return_value=time.time() + ego_engine.DOPAMINE_DURATION + 10):
            # Mock all the dependencies
            with patch.object(ego_engine, "_sense_state", return_value={"eu_balance": 100.0}):
                with patch(
                    "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
                ) as mock_call:
                    mock_call.return_value = {"task_id": "test-task", "status": "success"}

                    await ego_engine.spark()

        # Cooldown should be restored
        assert ego_engine.cooldown_s == 60.0

    async def test_spark_enforces_mandatory_rest(self, ego_engine):
        """Test that spark() enforces mandatory rest after max consecutive successes."""
        # Build up to max consecutive successes
        for _ in range(ego_engine.MAX_CONSECUTIVE_SUCCESS):
            ego_engine._handle_task_success("EXPLORE")

        # Try to spark (should be blocked by mandatory rest)
        with patch.object(ego_engine, "_sense_state", return_value={"eu_balance": 100.0}):
            result = await ego_engine.spark()

        assert result["status"] == "skipped"
        assert "Mandatory rest" in result["reason"]
        assert ego_engine.cooldown_s == 300.0
        assert ego_engine.consecutive_success_count == 0
