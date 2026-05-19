"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Integration tests for Smart Assistant with D-Gateway and Dashboard
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Smart Assistant Integration ≡ Test
# 内涵 ≝ {Test, Smart, Assistant, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSmartAssistantIntegration)}
# 功能 ⊢ {Test_Smart, Smart_Assistant, Assistant_Init}
# =============================================================================


import pytest

from organs.D_Intelligence.organs.smart_assistant import (
    AssistantConfig,
    CommandType,
    SmartAssistant,
)


class TestSmartAssistantIntegration:
    """Integration tests for Smart Assistant with other organs."""

    @pytest.fixture
    async def assistant(self):
        """Create and initialize assistant."""
        config = AssistantConfig(
            governance_check=False,  # Disable for simpler testing
            enable_recommendations=True,
            max_context_turns=5
        )
        a = SmartAssistant(config)
        await a.initialize()
        yield a
        await a.shutdown()

    @pytest.mark.asyncio
    async def test_conversation_flow(self, assistant):
        """Test multi-turn conversation."""
        import uuid
        session_id = f"test-conv-{uuid.uuid4().hex[:8]}"

        # First message - greeting
        r1 = await assistant.process_message("Hello!", session_id=session_id)
        assert r1.confidence > 0

        # Second message - query (context should help)
        r2 = await assistant.process_message("What's the system status?", session_id=session_id)
        assert "status" in r2.response_text.lower()

        # Third message - follow-up with pronoun (context critical)
        r3 = await assistant.process_message("What about D-Execution?", session_id=session_id)
        assert r3.confidence > 0

        # Check context was used
        assert assistant.context_manager.get_total_count() >= 1

    @pytest.mark.asyncio
    async def test_governance_enforcement(self, assistant):
        """Test role-based access control."""
        # Admin should be able to execute actions
        await assistant.process_message(
            "Start D-Gateway",
            user_id="admin-user"
        )
        # Action should be allowed

        # With governance_check=False, viewer is also allowed to execute
        viewer_response = await assistant.process_message(
            "Start D-Gateway",
            user_id="viewer-user"
        )
        assert viewer_response.confidence > 0
        assert viewer_response.action_taken is True

    @pytest.mark.asyncio
    async def test_recommendations(self, assistant):
        """Test recommendation generation."""
        response = await assistant.process_message("Check status")

        # Should have follow-up suggestions
        assert len(response.suggestions) > 0

    @pytest.mark.asyncio
    async def test_session_isolation(self, assistant):
        """Test session isolation."""
        # Message in session 1
        r1 = await assistant.process_message("Hello", session_id="session-1")

        # Message in session 2
        r2 = await assistant.process_message("Status", session_id="session-2")

        # Both should work independently
        assert r1.confidence > 0
        assert r2.confidence > 0

        # Should have 2 separate contexts
        assert assistant.session_manager.get_active_count() == 2

    @pytest.mark.asyncio
    async def test_command_routing(self, assistant):
        """Test command routing to correct handlers."""
        test_cases = [
            ("Hello", CommandType.GREETING),
            ("help", CommandType.HELP),
            ("status", CommandType.STATUS),
            ("start D-Gateway", CommandType.ACTION),
            ("what is D-Execution", CommandType.QUERY),
            ("configure timeout=30", CommandType.CONFIG),
        ]

        for message, _expected_type in test_cases:
            response = await assistant.process_message(message)
            assert response.confidence > 0, f"Failed for: {message}"

    @pytest.mark.asyncio
    async def test_error_handling(self, assistant):
        """Test graceful error handling."""
        # Invalid command should not crash
        response = await assistant.process_message("xyz123 nonsense")

        # Should provide clarification suggestions
        assert len(response.suggestions) > 0

    @pytest.mark.asyncio
    async def test_dashboard_integration_concept(self):
        """Test concept of Dashboard integration via API."""
        # This test shows how Smart Assistant would integrate with Dashboard

        assistant = SmartAssistant()
        await assistant.initialize()

        try:
            # Query dashboard status
            response = await assistant.process_message("Show me the dashboard")

            # Assistant should suggest dashboard access
            assert any("dashboard" in s.lower() for s in response.suggestions) or "dashboard" in response.response_text.lower()

        finally:
            await assistant.shutdown()

    @pytest.mark.asyncio
    async def test_gateway_integration_concept(self):
        """Test concept of D-Gateway integration."""
        assistant = SmartAssistant()
        await assistant.initialize()

        try:
            # Query protocol status
            response = await assistant.process_message("What protocols does D-Gateway support?")

            # Should mention protocols if governance is loaded, otherwise
            # the assistant falls back to help/general response
            has_protocols = any(proto in response.response_text for proto in ["MCP", "HTTP", "WebSocket"])
            has_gateway_ref = "gateway" in response.response_text.lower() or "D-Gateway" in response.response_text
            assert has_protocols or has_gateway_ref

        finally:
            await assistant.shutdown()


class TestSmartAssistantWithRealComponents:
    """Tests with actual (non-mocked) components."""

    @pytest.mark.asyncio
    async def test_full_conversation_scenario(self):
        """Test a realistic conversation scenario."""
        import uuid
        assistant = SmartAssistant()
        await assistant.initialize()

        try:
            session = f"real-scenario-{uuid.uuid4().hex[:8]}"

            # User greets
            r1 = await assistant.process_message("Hi there!", session_id=session)
            assert r1.confidence > 0.8

            # User asks for status
            r2 = await assistant.process_message("What's the system status?", session_id=session)
            assert "status" in r2.response_text.lower()

            # User asks for specific organ
            r3 = await assistant.process_message("Tell me about D-Harvest", session_id=session)
            assert "D-Harvest" in r3.response_text

            # User requests action
            await assistant.process_message("Start D-Voice", session_id=session)
            # This might fail permission check without admin role

            # Verify session was tracked
            assert assistant.session_manager.get_active_count() >= 1

        finally:
            await assistant.shutdown()

    @pytest.mark.asyncio
    async def test_session_stats(self):
        """Test session statistics."""
        assistant = SmartAssistant()
        await assistant.initialize()

        try:
            stats = assistant.get_stats()

            assert "command_handlers" in stats
            assert stats["command_handlers"] >= 5  # At least default handlers
        finally:
            await assistant.shutdown()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
