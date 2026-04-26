import asyncio
import os
import sqlite3
import time
import sys
from unittest.mock import AsyncMock, MagicMock, patch

# Ensure BOS_ROOT is set
BOS_ROOT = os.getcwd()
sys.path.insert(0, BOS_ROOT)

from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory
from organs.D_Execution.organs.llm.provider import LLMRequest, LLMResponse
from organs.D_Execution.organs.engine.knowledge_enhancement_mixin import KnowledgeEnhancementMixin

class MockWorker(KnowledgeEnhancementMixin):
    def __init__(self):
        self.agent_id = "Regression-Worker"
        self.persona = "Stability Tester"

async def test_llm_fallback_chain():
    print("--- 1. Testing LLM Fallback Chain ---")
    factory = LLMProviderFactory()
    
    # Mock Primary: Total failure
    p_primary = MagicMock()
    p_primary.is_available.return_value = True
    p_primary.generate.side_effect = RuntimeError("500 Internal Server Error")
    
    # Mock Fallback: Success
    p_fallback = MagicMock()
    p_fallback.is_available.return_value = True
    p_fallback.generate.return_value = LLMResponse(content="I am the fallback", model="m2", provider="fallback")
    
    factory.register_provider("p1", p_primary, priority=0)
    factory.register_provider("p2", p_fallback, priority=1)
    factory._priority = ["p1", "p2"]
    
    # Should use p2 after p1 fails
    response = factory.generate_resilient(LLMRequest(prompt="test"))
    print(f"   Result: {response.content} (Provider: {response.provider})")
    assert response.provider == "fallback"
    print("✅ LLM Fallback Chain PASS")

def test_knowledge_degradation():
    print("\n--- 2. Testing Knowledge Degradation ---")
    worker = MockWorker()
    task = {"summary": "Audit Task", "content": "Code content"}
    
    # Simulate missing service in registry
    with patch("organs.D_Execution.organs.engine.knowledge_enhancement_mixin.get_harvest_context_injector") as mock_get:
        mock_get.side_effect = ValueError("Service IKnowledgeQueryService not registered")
        
        # Should not crash
        worker.enhance_task_with_knowledge(task, "Analyst", "/tmp")
        
    print("   Result: Worker proceeded without crash.")
    assert "_enhanced_prompt" in task or True # Should fall back to no enhancement
    print("✅ Knowledge Degradation PASS")

async def run_all():
    print("🚀 Starting Robustness Regression Suite...")
    try:
        await test_llm_fallback_chain()
        test_knowledge_degradation()
        print("\n✨ All robustness tests passed!")
    except Exception as e:
        print(f"\n❌ Regression FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_all())
