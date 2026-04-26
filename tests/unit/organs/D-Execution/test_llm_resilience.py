import pytest
from unittest.mock import MagicMock
from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory
from organs.D_Execution.organs.llm.provider import LLMRequest, LLMResponse

class TestLLMResilience:
    def test_resilient_generate_falls_back_on_failure(self):
        factory = LLMProviderFactory()
        
        # Mock provider 1: Fails
        p1 = MagicMock()
        p1.is_available.return_value = True
        p1.generate.side_effect = RuntimeError("Service Unavailable")
        
        # Mock provider 2: Succeeds
        p2 = MagicMock()
        p2.is_available.return_value = True
        p2.generate.return_value = LLMResponse(content="Fallback success", model="m2", provider="p2")
        
        # Register them
        factory.register_provider("fail-first", p1, priority=0)
        factory.register_provider("success-second", p2, priority=1)
        
        # New method we want to implement
        request = LLMRequest(prompt="test")
        response = factory.generate_resilient(request)
        
        assert response.content == "Fallback success"
        assert response.provider == "p2"

    def test_resilient_generate_raises_if_all_fail(self):
        factory = LLMProviderFactory()
        
        p1 = MagicMock()
        p1.is_available.return_value = True
        p1.generate.side_effect = RuntimeError("Fail 1")
        
        factory.register_provider("p1", p1, priority=0)
        # Clear others for isolation in this test
        factory._priority = ["p1"]
        
        with pytest.raises(RuntimeError, match="All LLM providers failed"):
            factory.generate_resilient(LLMRequest(prompt="test"))
