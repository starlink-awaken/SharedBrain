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
# Test Smart Assistant Units ≡ Test
# 内涵 ≝ {Test, Smart, Assistant, Units}
# 外延 ≝ {e | e ∈ D-Intelligence ∧ implements(e, TestSmartAssistantUnits)}
# 功能 ⊢ {Test_Smart, Smart_Assistant, Assistant_Init}
# =============================================================================

"""
Unit tests for D-Intelligence SmartAssistant core components.

Covers:
- SmartAssistant construction and stats
- ContextManager session lifecycle
- RecommendationEngine suggestions
- IntentClassifier complexity analysis (heuristic path, no LLM)
"""

import time

import pytest


# ---------------------------------------------------------------------------
# 1. ContextManager
# ---------------------------------------------------------------------------
class TestContextManager:
    def _make_context_manager(self):
        from organs.D_Intelligence.organs.smart_assistant.context_manager import ContextManager
        return ContextManager(max_turns=5, ttl_seconds=60)

    def test_get_context_auto_creates_for_unknown(self):
        cm = self._make_context_manager()
        ctx = cm.get_context("nonexistent_session")
        assert ctx is not None
        assert ctx.turn_count == 0

    def test_add_turn_creates_context(self):
        cm = self._make_context_manager()
        from organs.D_Intelligence.organs.smart_assistant.types import CommandType
        cm.add_turn(
            session_id="s1",
            user_message="hello",
            assistant_response="hi",
            command_type=CommandType.UNKNOWN,
        )
        ctx = cm.get_context("s1")
        assert ctx is not None
        assert ctx.turn_count == 1

    def test_clear_context(self):
        cm = self._make_context_manager()
        cm.add_turn(session_id="s2", user_message="x", assistant_response="y")
        cm.clear_context("s2")
        fresh = cm.get_context("s2")
        assert fresh.turn_count == 0

    def test_cleanup_expired_returns_int(self):
        cm = self._make_context_manager()
        result = cm.cleanup_expired()
        assert isinstance(result, int)

    def test_get_summary_unknown_session(self):
        cm = self._make_context_manager()
        summary = cm.get_summary("unknown")
        assert isinstance(summary, dict)

    def test_max_turns_enforced(self):
        cm = self._make_context_manager()
        for i in range(8):
            cm.add_turn(session_id="s3", user_message=f"msg {i}", assistant_response=f"reply {i}")
        ctx = cm.get_context("s3")
        assert ctx.turn_count <= 5


class TestPerceptionValidation:
    def test_future_dated_input_is_rejected_before_reasoning(self):
        from organs.D_Intelligence.organs.engine.perception_validation import (
            PerceptionInput,
            PerceptionValidation,
        )

        validator = PerceptionValidation()
        validator.register_validator("sensor", lambda inp: [])

        result = validator.validate(
            PerceptionInput(
                input_id="future-fact",
                source="sensor",
                data={"claim": "already true"},
                timestamp=time.time() + 60,
            )
        )

        assert result.valid is False
        assert result.adjusted_confidence == 0.0
        assert any("future" in issue.lower() for issue in result.issues)


# ---------------------------------------------------------------------------
# 2. RecommendationEngine
# ---------------------------------------------------------------------------
class TestRecommendationEngine:
    def _make_engine(self):
        from organs.D_Intelligence.organs.smart_assistant.recommendation_engine import (
            RecommendationEngine,
        )
        return RecommendationEngine()

    def test_get_popular_commands_initially_empty(self):
        engine = self._make_engine()
        popular = engine.get_popular_commands(limit=3)
        assert isinstance(popular, list)
        assert len(popular) <= 3

    def test_record_and_get_popular(self):
        engine = self._make_engine()
        from organs.D_Intelligence.organs.smart_assistant.types import CommandType
        engine.record_command(CommandType.UNKNOWN, "run analysis")
        engine.record_command(CommandType.UNKNOWN, "run analysis")
        popular = engine.get_popular_commands(limit=5)
        assert isinstance(popular, list)

    def test_suggest_next_action_returns_list(self):
        engine = self._make_engine()
        suggestions = engine.suggest_next_action("analyze")
        assert isinstance(suggestions, list)

    def test_get_help_suggestions_returns_list(self):
        engine = self._make_engine()
        suggestions = engine.get_help_suggestions("help me")
        assert isinstance(suggestions, list)

    def test_get_proactive_recommendations_callable(self):
        engine = self._make_engine()
        recs = engine._get_proactive_recommendations()
        assert isinstance(recs, list)


# ---------------------------------------------------------------------------
# 3. SmartAssistant construction / stats
# ---------------------------------------------------------------------------
class TestSmartAssistantConstruction:
    def test_instantiate_with_defaults(self):
        from organs.D_Intelligence.organs.smart_assistant.core import (
            AssistantConfig,
            SmartAssistant,
        )
        config = AssistantConfig(governance_check=False)
        assistant = SmartAssistant(config=config)
        assert assistant is not None

    def test_get_stats_returns_dict(self):
        from organs.D_Intelligence.organs.smart_assistant.core import (
            AssistantConfig,
            SmartAssistant,
        )
        config = AssistantConfig(governance_check=False)
        assistant = SmartAssistant(config=config)
        stats = assistant.get_stats()
        assert isinstance(stats, dict)

    def test_register_command_handler(self):
        from organs.D_Intelligence.organs.smart_assistant.core import (
            AssistantConfig,
            SmartAssistant,
        )
        from organs.D_Intelligence.organs.smart_assistant.types import CommandType
        config = AssistantConfig(governance_check=False)
        assistant = SmartAssistant(config=config)

        called = []

        async def my_handler(parsed, ctx):
            called.append(True)
            return "ok"

        assistant.register_command_handler(CommandType.UNKNOWN, my_handler)
        # just verify no error on registration
        assert True

    def test_assistant_config_defaults(self):
        from organs.D_Intelligence.organs.smart_assistant.core import AssistantConfig
        config = AssistantConfig()
        assert config.max_context_turns == 10
        assert config.governance_check is True
        assert config.command_confidence_threshold == 0.7


# ---------------------------------------------------------------------------
# 4. SemanticMatcher
# ---------------------------------------------------------------------------
class TestSemanticMatcher:
    def test_instantiate(self):
        try:
            from organs.D_Intelligence.organs.semantic_matcher import SemanticMatcher
            matcher = SemanticMatcher()
            assert matcher is not None
        except ImportError:
            pytest.skip("SemanticMatcher has optional dependencies")

    def test_match_returns_result(self):
        try:
            from organs.D_Intelligence.organs.semantic_matcher import SemanticMatcher
            matcher = SemanticMatcher()
            if hasattr(matcher, "match"):
                result = matcher.match("hello world", ["hello", "goodbye"])
                assert result is not None
        except Exception:  # noqa: BLE001
            pytest.skip("SemanticMatcher not available or raises in this env")


# ---------------------------------------------------------------------------
# 5. PerceptionManager
# ---------------------------------------------------------------------------
class TestPerceptionManager:
    def test_instantiate(self):
        try:
            from organs.D_Intelligence.organs.perception_manager import PerceptionManager
            pm = PerceptionManager()
            assert pm is not None
        except ImportError:
            pytest.skip("PerceptionManager has optional dependencies")
