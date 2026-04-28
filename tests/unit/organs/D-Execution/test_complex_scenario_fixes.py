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
