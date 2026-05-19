"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Unit tests for Smart Assistant
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Smart Assistant ≡ Test
# 内涵 ≝ {Test, Smart, Assistant}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSmartAssistant)}
# 功能 ⊢ {Test_Smart, Smart_Assistant, Assistant_Init}
# =============================================================================


from unittest.mock import MagicMock

import pytest

from organs.D_Intelligence.organs.smart_assistant import (
    AssistantConfig,
    CommandParser,
    CommandType,
    ContextManager,
    GovernanceIntegration,
    RecommendationEngine,
    SessionManager,
    SmartAssistant,
)
from organs.D_Intelligence.organs.smart_assistant.core import AssistantResponse


class TestCommandParser:
    """Tests for CommandParser."""

    def test_parse_greeting(self):
        parser = CommandParser()

        result = parser.parse("Hello there!")

        assert result.command_type == CommandType.GREETING
        assert result.confidence >= 0.9

    def test_parse_status(self):
        parser = CommandParser()

        result = parser.parse("What's the system status?")

        assert result.command_type == CommandType.STATUS
        assert result.confidence >= 0.8

    def test_parse_query(self):
        parser = CommandParser()

        result = parser.parse("Show me information about D-Execution")

        assert result.command_type == CommandType.QUERY
        assert "D-Execution" in result.entities.get("organ", "")

    def test_parse_action(self):
        parser = CommandParser()

        result = parser.parse("Start D-Gateway service")

        assert result.command_type == CommandType.ACTION
        assert result.parameters.get("action") == "start"

    def test_parse_unknown(self):
        parser = CommandParser()

        result = parser.parse("xyz123 nonsense")

        assert result.command_type == CommandType.UNKNOWN

    def test_entity_extraction(self):
        parser = CommandParser()

        result = parser.parse("Check D-Execution status at /path/to/file.json")

        assert "D-Execution" in result.entities.get("organ", "")
        # File path extraction captures extension
        assert "json" in str(result.entities.get("file_path", ""))

    def test_context_boost(self):
        parser = CommandParser()
        context = MagicMock()
        context.last_command_type = CommandType.QUERY

        # Follow-up question with pronoun
        result = parser.parse("What about that?", context)

        # Should be boosted to QUERY based on context
        assert CommandType.QUERY in result.intent_scores


class TestContextManager:
    """Tests for ContextManager."""

    def test_get_context(self):
        manager = ContextManager()

        context = manager.get_context("test-session")

        assert context is not None
        assert context.session_id == "test-session"

    def test_add_turn(self):
        manager = ContextManager()

        manager.add_turn(
            "test-session",
            "Hello",
            "Hi there!",
            command_type=CommandType.GREETING
        )

        context = manager.get_context("test-session")
        assert len(context.turns) == 1
        assert context.turns[0].user_message == "Hello"

    def test_context_ttl(self):
        manager = ContextManager(ttl_seconds=0.001)

        # Add a turn
        manager.add_turn("test-session", "Hello", "Hi!")

        # Wait for TTL
        import time
        time.sleep(0.01)

        # Get context - should be expired and reset
        context = manager.get_context("test-session")
        assert len(context.turns) == 0  # Reset

    def test_max_turns(self):
        manager = ContextManager(max_turns=3)

        # Add more turns than max
        for i in range(5):
            manager.add_turn("test-session", f"Message {i}", f"Response {i}")

        context = manager.get_context("test-session")
        assert len(context.turns) == 3  # Trimmed to max

    def test_get_referenced_entities(self):
        manager = ContextManager()

        manager.add_turn("test-session", "Hello", "Hi!", entities={"organ": "D-Test"})
        manager.add_turn("test-session", "Status?", "OK", entities={"status": "healthy"})

        entities = manager.get_referenced_entities("test-session")

        assert entities["organ"] == "D-Test"
        assert entities["status"] == "healthy"


class TestSessionManager:
    """Tests for SessionManager."""

    def test_create_session(self):
        manager = SessionManager()

        session = manager.get_or_create_session(user_id="test-user")

        assert session.session_id is not None
        assert session.user_id == "test-user"
        assert session.active is True

    def test_get_existing_session(self):
        manager = SessionManager()

        session1 = manager.get_or_create_session(user_id="test-user")
        session2 = manager.get_or_create_session(session_id=session1.session_id)

        assert session1.session_id == session2.session_id

    def test_end_session(self):
        manager = SessionManager()

        session = manager.get_or_create_session()
        session_id = session.session_id

        result = manager.end_session(session_id)

        assert result is True
        assert manager.get_session(session_id) is None

    def test_increment_command_count(self):
        manager = SessionManager()

        session = manager.get_or_create_session()

        manager.increment_command_count(session.session_id)
        manager.increment_command_count(session.session_id)

        assert session.command_count == 2

    def test_cleanup_expired(self):
        manager = SessionManager(default_ttl_seconds=0.001)

        manager.get_or_create_session()

        # Wait for expiry
        import time
        time.sleep(0.01)

        cleared = manager.cleanup_expired()

        assert cleared == 1


class TestRecommendationEngine:
    """Tests for RecommendationEngine."""

    def test_get_follow_up_recommendations(self):
        engine = RecommendationEngine()

        parsed = MagicMock()
        parsed.command_type = CommandType.STATUS
        parsed.parameters = {}

        recs = engine._get_follow_up_recommendations(parsed)

        assert len(recs) > 0
        assert any("status" in r.text.lower() for r in recs)

    def test_get_context_recommendations_new_user(self):
        engine = RecommendationEngine()

        context = MagicMock()
        context.turn_count = 1

        recs = engine._get_context_recommendations(context)

        assert any(r.category == "onboarding" for r in recs)

    def test_record_command(self):
        engine = RecommendationEngine()

        engine.record_command(CommandType.QUERY, "test")
        engine.record_command(CommandType.QUERY, "test")
        engine.record_command(CommandType.ACTION, "run")

        popular = engine.get_popular_commands()

        assert len(popular) == 2
        assert popular[0][1] == 2  # test command was recorded twice


class TestGovernanceIntegration:
    """Tests for GovernanceIntegration."""

    @pytest.mark.asyncio
    async def test_admin_permissions(self):
        gov = GovernanceIntegration()
        await gov.initialize()

        allowed = await gov.check_permission("admin-user", CommandType.ACTION, {})

        assert allowed is True

    @pytest.mark.asyncio
    async def test_viewer_restrictions(self):
        gov = GovernanceIntegration()
        await gov.initialize()

        # Viewers cannot execute actions
        allowed = await gov.check_permission("viewer-user", CommandType.ACTION, {})

        assert allowed is False

    @pytest.mark.asyncio
    async def test_operator_permissions(self):
        gov = GovernanceIntegration()
        await gov.initialize()

        # Operators can execute but not configure
        can_execute = await gov.check_permission("operator-user", CommandType.ACTION, {})
        can_configure = await gov.check_permission("operator-user", CommandType.CONFIG, {})

        assert can_execute is True
        assert can_configure is False

    def test_assign_role(self):
        gov = GovernanceIntegration()

        gov.assign_role("new-user", "admin")
        permissions = gov.get_user_permissions("new-user")

        assert permissions["role"] == "admin"

    def test_list_roles(self):
        gov = GovernanceIntegration()

        roles = gov.list_roles()

        assert len(roles) >= 4  # admin, operator, viewer, restricted

    @pytest.mark.asyncio
    async def test_initialize_uses_injected_role_manager_factory(self):
        calls: list[str] = []

        class _RoleManager:
            pass

        def _factory() -> _RoleManager:
            calls.append("loaded")
            return _RoleManager()

        gov = GovernanceIntegration(role_manager_factory=_factory)

        await gov.initialize()

        assert calls == ["loaded"]


class TestSmartAssistant:
    """Tests for SmartAssistant."""

    @pytest.mark.asyncio
    async def test_initialization(self):
        assistant = SmartAssistant()

        await assistant.initialize()

        assert assistant._running is True

        await assistant.shutdown()

    @pytest.mark.asyncio
    async def test_process_message_greeting(self):
        assistant = SmartAssistant()
        await assistant.initialize()

        response = await assistant.process_message("Hello!")

        assert isinstance(response, AssistantResponse)
        assert len(response.response_text) > 0

        await assistant.shutdown()

    @pytest.mark.asyncio
    async def test_process_message_help(self):
        assistant = SmartAssistant()
        await assistant.initialize()

        response = await assistant.process_message("help")

        assert "help" in response.response_text.lower() or "available" in response.response_text.lower()

        await assistant.shutdown()

    @pytest.mark.asyncio
    async def test_process_message_status(self):
        assistant = SmartAssistant()
        await assistant.initialize()

        response = await assistant.process_message("status")

        assert "status" in response.response_text.lower()

        await assistant.shutdown()

    @pytest.mark.asyncio
    async def test_process_message_with_session(self):
        assistant = SmartAssistant()
        await assistant.initialize()

        response1 = await assistant.process_message("Hello", session_id="test-session")
        response2 = await assistant.process_message("What's the status?", session_id="test-session")

        assert response1.confidence > 0
        assert response2.confidence > 0

        await assistant.shutdown()

    @pytest.mark.asyncio
    async def test_low_confidence_clarification(self):
        assistant = SmartAssistant(config=AssistantConfig(command_confidence_threshold=0.95))
        await assistant.initialize()

        # Ambiguous message
        response = await assistant.process_message("xyz123")

        # Should ask for clarification
        assert len(response.suggestions) > 0

        await assistant.shutdown()

    def test_register_handler(self):
        assistant = SmartAssistant()
        handler = MagicMock()

        assistant.register_command_handler(CommandType.QUERY, handler)

        assert assistant._command_handlers[CommandType.QUERY] == handler

    def test_get_stats(self):
        assistant = SmartAssistant()

        stats = assistant.get_stats()

        assert "sessions_active" in stats
        assert "command_handlers" in stats


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
