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
# Test Cognitive Feedback Bridge ≡ Test
# 内涵 ≝ {Test, Cognitive, Feedback, Bridge}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestCognitiveFeedbackBridge)}
# 功能 ⊢ {Test_Cognitive, Cognitive_Feedback, Feedback_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

from unittest.mock import MagicMock, patch

import pytest

from organs.D_Genesis.organs.cognitive_feedback_bridge import (
    CognitiveFeedbackBridge,
    FeedbackExperience,
)

# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture()
def bridge() -> CognitiveFeedbackBridge:
    """Return a CognitiveFeedbackBridge with a mocked scheduler."""
    b = CognitiveFeedbackBridge()
    mock_scheduler = MagicMock()
    mock_scheduler._orchestrator = None
    mock_scheduler._triggers = [MagicMock(min_experiences=20)]
    mock_scheduler.notify_experience = MagicMock()
    b._evolution_scheduler = mock_scheduler
    return b


# ------------------------------------------------------------------
# Tests
# ------------------------------------------------------------------


class TestProcessThinkResult:
    """Tests for process_think_result."""

    def test_basic_think_output(self, bridge: CognitiveFeedbackBridge) -> None:
        """A think output with recommended_mode produces at least one experience."""
        think = {
            "recommended_mode": "council",
            "thinking_steps": ["analyse", "decide"],
            "problem_type": "architecture",
            "confidence": 0.8,
        }
        result = bridge.process_think_result(think)

        assert result["experiences_recorded"] >= 1
        assert isinstance(result["evolution_triggered"], bool)
        assert bridge.experience_count >= 1

    def test_empty_think_output(self, bridge: CognitiveFeedbackBridge) -> None:
        """Empty input records nothing and does not crash."""
        result = bridge.process_think_result({})
        assert result == {"experiences_recorded": 0, "evolution_triggered": False}
        assert bridge.experience_count == 0

    def test_none_think_output(self, bridge: CognitiveFeedbackBridge) -> None:
        """None-ish input is handled gracefully."""
        result = bridge.process_think_result(None)  # type: ignore[arg-type]
        assert result["experiences_recorded"] == 0

    def test_multiple_insights(self, bridge: CognitiveFeedbackBridge) -> None:
        """Five insights produce five insight experiences (plus strategy)."""
        think = {
            "insights": [f"insight_{i}" for i in range(5)],
            "problem_type": "scaling",
            "confidence": 0.7,
        }
        result = bridge.process_think_result(think)

        assert result["experiences_recorded"] == 5
        sources = [e.source for e in bridge._experiences]
        assert sources.count("think_insight") == 5

    def test_decisions_recorded(self, bridge: CognitiveFeedbackBridge) -> None:
        """Decisions list items become decision experiences."""
        think = {
            "decisions": ["approve_rfc", "scale_horizontally"],
            "confidence": 0.9,
        }
        result = bridge.process_think_result(think)

        assert result["experiences_recorded"] == 2
        assert all(e.source == "think_decision" for e in bridge._experiences)

    def test_analysis_recorded(self, bridge: CognitiveFeedbackBridge) -> None:
        """An analysis string becomes one analysis experience."""
        think = {
            "analysis": "System under high load, recommend throttling",
            "confidence": 0.6,
        }
        result = bridge.process_think_result(think)

        assert result["experiences_recorded"] == 1
        assert bridge._experiences[0].source == "think_analysis"

    def test_combined_fields(self, bridge: CognitiveFeedbackBridge) -> None:
        """All field types together produce the correct total."""
        think = {
            "insights": ["a", "b"],
            "decisions": ["d1"],
            "recommended_mode": "red_team",
            "analysis": "deep analysis",
            "problem_type": "security",
            "confidence": 0.85,
        }
        result = bridge.process_think_result(think)

        # 2 insights + 1 decision + 1 strategy + 1 analysis = 5
        assert result["experiences_recorded"] == 5

    def test_confidence_used_as_reward(self, bridge: CognitiveFeedbackBridge) -> None:
        """Confidence maps to the reward field on experiences."""
        think = {
            "recommended_mode": "first_principles",
            "confidence": 0.95,
        }
        bridge.process_think_result(think)

        assert bridge._experiences[0].reward == 0.95


class TestProcessGovernanceDecision:
    """Tests for process_governance_decision."""

    def test_basic_decision(self, bridge: CognitiveFeedbackBridge) -> None:
        """A governance decision records one experience with correct reward."""
        decision = {
            "decision_type": "approve_deployment",
            "outcome": "success",
            "confidence": 0.9,
            "reasoning": "All tests passed",
        }
        result = bridge.process_governance_decision(decision)

        assert result["experiences_recorded"] == 1
        exp = bridge._experiences[0]
        assert exp.source == "governance_decision"
        assert exp.action == "approve_deployment"
        assert exp.reward == 0.9

    def test_empty_decision(self, bridge: CognitiveFeedbackBridge) -> None:
        """Empty decision dict records nothing."""
        result = bridge.process_governance_decision({})
        assert result["experiences_recorded"] == 0

    def test_none_decision(self, bridge: CognitiveFeedbackBridge) -> None:
        """None input handled gracefully."""
        result = bridge.process_governance_decision(None)  # type: ignore[arg-type]
        assert result["experiences_recorded"] == 0

    def test_missing_fields_use_defaults(self, bridge: CognitiveFeedbackBridge) -> None:
        """Missing fields fall back to safe defaults."""
        decision = {"decision_type": "rollback"}
        result = bridge.process_governance_decision(decision)

        assert result["experiences_recorded"] == 1
        exp = bridge._experiences[0]
        assert exp.action == "rollback"
        assert exp.reward == 0.5  # default confidence


class TestEvolutionTrigger:
    """Tests for evolution trigger notification."""

    def test_below_threshold_no_trigger(self, bridge: CognitiveFeedbackBridge) -> None:
        """Under the threshold, evolution_triggered is False."""
        think = {"recommended_mode": "council", "confidence": 0.5}
        result = bridge.process_think_result(think)
        assert result["evolution_triggered"] is False

    def test_above_threshold_triggers(self, bridge: CognitiveFeedbackBridge) -> None:
        """When accumulated experiences exceed threshold, triggered is True."""
        # Set threshold low for testing
        bridge._evolution_scheduler._triggers[0].min_experiences = 3

        think = {
            "insights": ["a", "b", "c"],
            "confidence": 0.7,
        }
        result = bridge.process_think_result(think)

        assert result["evolution_triggered"] is True
        bridge._evolution_scheduler.notify_experience.assert_called()

    def test_scheduler_notified_with_count(self, bridge: CognitiveFeedbackBridge) -> None:
        """Scheduler.notify_experience is called with the current count."""
        think = {"recommended_mode": "debate", "confidence": 0.5}
        bridge.process_think_result(think)

        bridge._evolution_scheduler.notify_experience.assert_called_once_with(1)


class TestLazyLoad:
    """Tests for lazy-loading of EvolutionScheduler."""

    def test_scheduler_not_loaded_at_init(self) -> None:
        """Scheduler is None right after construction."""
        b = CognitiveFeedbackBridge()
        assert b._evolution_scheduler is None

    def test_scheduler_loaded_on_first_use(self) -> None:
        """Calling _get_scheduler populates the cached instance."""
        b = CognitiveFeedbackBridge()
        with patch("importlib.import_module") as mock_import:
            mock_mod = MagicMock()
            mock_import.return_value = mock_mod
            scheduler = b._get_scheduler()

            mock_import.assert_called_once_with("organs.D_Genesis.organs.evolution_scheduler")
            assert scheduler is mock_mod.EvolutionScheduler()

    def test_scheduler_cached_after_first_load(self) -> None:
        """Subsequent _get_scheduler calls return the cached instance."""
        b = CognitiveFeedbackBridge()
        with patch("importlib.import_module") as mock_import:
            mock_mod = MagicMock()
            mock_import.return_value = mock_mod
            s1 = b._get_scheduler()
            s2 = b._get_scheduler()

            # importlib called only once
            mock_import.assert_called_once()
            assert s1 is s2


class TestFeedbackExperience:
    """Tests for the FeedbackExperience dataclass."""

    def test_defaults(self) -> None:
        exp = FeedbackExperience(
            source="test",
            action="act",
            reward=0.5,
            state={},
            next_state={},
        )
        assert exp.done is True
        assert exp.timestamp > 0
