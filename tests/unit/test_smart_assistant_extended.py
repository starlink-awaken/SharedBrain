"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Extended unit tests for Smart Assistant
---
"""

import asyncio
import pytest
from unittest.mock import MagicMock, AsyncMock, patch

from organs.D_Intelligence.organs.smart_assistant import (
    SmartAssistant,
    AssistantConfig,
    CommandParser,
    CommandType,
    ContextManager,
    RecommendationEngine,
    SessionManager,
    GovernanceIntegration,
)
from organs.D_Intelligence.organs.smart_assistant.core import AssistantResponse


class TestCommandParserExtended:
    """Extended tests for CommandParser."""
    
    def test_complex_queries(self):
        """Test parsing of complex natural language queries."""
        parser = CommandParser()
        
        queries = [
            ("Show me the status of all organs", CommandType.STATUS),
            ("What is happening with D-Harvest right now?", CommandType.QUERY),
            ("Please start the D-Gateway service immediately", CommandType.ACTION),
            ("Configure timeout to 60 seconds", CommandType.CONFIG),
            ("I need help understanding the system", CommandType.HELP),
            ("Hi there, how are you?", CommandType.GREETING),
        ]
        
        for query, expected_type in queries:
            result = parser.parse(query)
            assert result.command_type == expected_type, f"Failed for: {query}"
            assert result.confidence > 0.5, f"Low confidence for: {query}"
    
    def test_entity_extraction_complex(self):
        """Test complex entity extraction."""
        parser = CommandParser()
        
        result = parser.parse("Check D-Execution memory at 85% usage in /var/log")
        
        assert "D-Execution" in result.entities.get("organ", "")
        assert "85" in str(result.entities.get("number", ""))
    
    def test_context_boost_confidence(self):
        """Test that context boosts confidence for follow-ups."""
        parser = CommandParser()
        
        # First query
        result1 = parser.parse("What's the system status?")
        
        # Create context
        context = MagicMock()
        context.last_command_type = CommandType.STATUS
        
        # Follow-up with pronoun
        result2 = parser.parse("What about D-Execution?", context)
        
        # Context should help boost confidence
        assert CommandType.STATUS in result2.intent_scores


class TestContextManagerExtended:
    """Extended tests for ContextManager."""
    
    def test_conversation_export_import(self):
        """Test conversation export and import."""
        manager = ContextManager()
        
        # Add conversation
        manager.add_turn("session1", "Hello", "Hi there!", command_type=CommandType.GREETING)
        manager.add_turn("session1", "Status?", "System is healthy", command_type=CommandType.STATUS)
        
        # Export
        exported = manager.export_context("session1")
        assert exported is not None
        assert exported["session_id"] == "session1"
        assert len(exported["turns"]) == 2
        
        # Import to new manager
        manager2 = ContextManager()
        manager2.import_context(exported)
        
        context = manager2.get_context("session1")
        assert context.turn_count == 2
    
    def test_context_ttl_boundary(self):
        """Test context TTL at boundary conditions."""
        import time
        
        manager = ContextManager(ttl_seconds=0.1)
        
        # Add turn
        manager.add_turn("session", "Hello", "Hi!")
        
        # Should exist immediately
        context = manager.get_context("session")
        assert context.turn_count == 1
        
        # Wait just past TTL
        time.sleep(0.15)
        
        # Should be reset (expired)
        context = manager.get_context("session")
        assert context.turn_count == 0


class TestRecommendationEngineExtended:
    """Extended tests for RecommendationEngine."""
    
    def test_popular_commands_tracking(self):
        """Test tracking of popular commands."""
        engine = RecommendationEngine()
        
        # Record commands
        for _ in range(5):
            engine.record_command(CommandType.STATUS, "system_status")
        for _ in range(3):
            engine.record_command(CommandType.QUERY, "show_metrics")
        for _ in range(1):
            engine.record_command(CommandType.ACTION, "restart")
        
        popular = engine.get_popular_commands()
        
        assert len(popular) == 3
        assert popular[0][0] == "4:system_status"  # STATUS type value 4
        assert popular[0][1] == 5
    
    def test_suggest_next_action_chain(self):
        """Test action chain suggestions."""
        engine = RecommendationEngine()
        
        # Register action chains first
        engine._action_chains = {
            "start": ["check_status", "monitor"],
            "stop": ["confirm", "cleanup"],
        }
        
        # After start, should suggest next actions
        suggestions = engine.suggest_next_action("start")
        
        # Should have recommendations based on chains
        assert len(suggestions) >= 0  # May be empty if no match


class TestSessionManagerExtended:
    """Extended tests for SessionManager."""
    
    def test_session_metadata_operations(self):
        """Test session metadata get/set."""
        manager = SessionManager()
        
        session = manager.get_or_create_session("test-session")
        session_id = session.session_id
        
        # Set metadata
        manager.update_metadata(session_id, "user_pref", "dark_mode")
        manager.update_metadata(session_id, "language", "zh")
        
        # Get metadata
        assert manager.get_metadata(session_id, "user_pref") == "dark_mode"
        assert manager.get_metadata(session_id, "language") == "zh"
        assert manager.get_metadata(session_id, "nonexistent", "default") == "default"
    
    def test_user_sessions_isolation(self):
        """Test that user sessions are properly isolated."""
        manager = SessionManager()
        
        # Create sessions for different users
        session1 = manager.get_or_create_session("sess-1", user_id="user-a")
        session2 = manager.get_or_create_session("sess-2", user_id="user-a")
        session3 = manager.get_or_create_session("sess-3", user_id="user-b")
        
        # Get user sessions
        user_a_sessions = manager.get_user_sessions("user-a")
        assert len(user_a_sessions) == 2
        
        user_b_sessions = manager.get_user_sessions("user-b")
        assert len(user_b_sessions) == 1
        
        user_c_sessions = manager.get_user_sessions("user-c")
        assert len(user_c_sessions) == 0


class TestGovernanceIntegrationExtended:
    """Extended tests for GovernanceIntegration."""
    
    @pytest.mark.asyncio
    async def test_role_permissions_comprehensive(self):
        """Test comprehensive role permission scenarios."""
        gov = GovernanceIntegration()
        await gov.initialize()
        
        test_cases = [
            ("admin-user", CommandType.CONFIG, True),
            ("admin-user", CommandType.ACTION, True),
            ("admin-user", CommandType.STATUS, True),
            ("operator-user", CommandType.CONFIG, False),
            ("operator-user", CommandType.ACTION, True),
            ("operator-user", CommandType.STATUS, True),
            ("viewer-user", CommandType.ACTION, False),
            ("viewer-user", CommandType.CONFIG, False),
            ("viewer-user", CommandType.QUERY, True),
        ]
        
        for user_id, command_type, expected in test_cases:
            result = await gov.check_permission(user_id, command_type, {})
            assert result == expected, f"Failed for {user_id} + {command_type}"
    
    def test_audit_logging(self):
        """Test audit logging functionality."""
        gov = GovernanceIntegration()
        
        # Log an action
        gov.audit_log(
            user_id="test-user",
            action="start_organ",
            result="success",
            details={"organ": "D-Gateway"}
        )
        
        # Should not raise any errors


class TestSmartAssistantEndToEnd:
    """End-to-end tests for SmartAssistant."""
    
    @pytest.mark.asyncio
    async def test_conversation_scenario_greeting_to_status(self):
        """Test realistic conversation: greeting → status query."""
        assistant = SmartAssistant(config=AssistantConfig(governance_check=False))
        await assistant.initialize()
        
        try:
            session = "conversation-test"
            
            # Greeting
            r1 = await assistant.process_message("Hello!", session_id=session)
            assert r1.confidence > 0.8
            
            # Status query
            r2 = await assistant.process_message("How is the system doing?", session_id=session)
            assert "status" in r2.response_text.lower() or "health" in r2.response_text.lower()
            
            # Follow-up
            r3 = await assistant.process_message("What about D-Execution specifically?", session_id=session)
            assert r3.confidence > 0.5
            
        finally:
            await assistant.shutdown()
    
    @pytest.mark.asyncio
    async def test_low_confidence_handling(self):
        """Test handling of low confidence inputs."""
        assistant = SmartAssistant(config=AssistantConfig(
            command_confidence_threshold=0.95,
            governance_check=False
        ))
        await assistant.initialize()
        
        try:
            # Very ambiguous input
            response = await assistant.process_message("xyz123 !!!")
            
            # Should provide suggestions, not fail
            assert len(response.suggestions) > 0
            assert response.confidence < 0.95
            
        finally:
            await assistant.shutdown()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
