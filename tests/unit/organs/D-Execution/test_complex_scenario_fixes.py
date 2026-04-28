import pytest
from unittest.mock import MagicMock

from organs.D_Genesis.organs.evolution_forge import EvolutionForge


class TestComplexScenarioFixes:
    def test_evolution_forge_handles_async_gen_response(self):
        forge = EvolutionForge()

        # Mock LLM provider returning an async generator (simulating OpenAI stream)
        async def async_gen():
            yield "class "
            yield "EvolvedTool:"
            yield " pass"

        mock_llm = MagicMock()
        mock_llm.generate.return_value = async_gen()

        result = forge._generate_response(mock_llm, "test prompt")

        # [FIX] Check for .text property on the returned object
        assert result.text == "class EvolvedTool: pass"

    def test_evolution_forge_handles_coroutine_response(self):
        forge = EvolutionForge()

        # Mock LLM provider returning a coroutine (async function)
        async def async_resp():
            return "evolved_code_here"

        mock_llm = MagicMock()
        mock_llm.generate.return_value = async_resp()

        result = forge._generate_response(mock_llm, "test prompt")

        assert result.text == "evolved_code_here"

    def test_agent_daemon_base_respects_instance_id(self):
        from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase
        
        class MockDaemon(AgentDaemonBase):
            def process_task(self, task_payload):
                return {"status": "SUCCESS"}
        
        # Test case: Pass an explicit instance_id
        # Note: This is expected to fail currently because __init__ doesn't accept it
        try:
            daemon = MockDaemon(
                agent_id="test-agent",
                persona="Test Persona",
                capabilities=["test"],
                instance_id="stable-instance-id"
            )
            assert daemon.instance_id == "stable-instance-id"
        except TypeError:
            pytest.fail("AgentDaemonBase.__init__ does not accept instance_id parameter")

    def test_claude_worker_has_enhanced_capabilities(self):
        from organs.D_Execution.organs.engine.claude_worker import ClaudeWorker
        
        worker = ClaudeWorker()
        
        # Verify expanded capabilities
        assert "code.*" in worker.capabilities
        assert "task.*" in worker.capabilities
        assert "infra.*" in worker.capabilities
        assert "knowledge.*" in worker.capabilities
