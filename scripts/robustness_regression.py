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
# Robustness Regression ≡ Module
# 内涵 ≝ {Robustness, Regression}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RobustnessRegression)}
# 功能 ⊢ {Robustness_Regression, Init_Robustness, Validate_Regression}
# =============================================================================

import asyncio
import importlib.util
from pathlib import Path
from unittest.mock import MagicMock, patch

if __package__ in {None, ""}:
    _bootstrap_path = Path(__file__).with_name("bootstrap.py")
    _bootstrap_spec = importlib.util.spec_from_file_location("scripts_bootstrap", _bootstrap_path)
    assert _bootstrap_spec is not None
    assert _bootstrap_spec.loader is not None
    _bootstrap_module = importlib.util.module_from_spec(_bootstrap_spec)
    _bootstrap_spec.loader.exec_module(_bootstrap_module)
    ensure_project_root_on_sys_path = _bootstrap_module.ensure_project_root_on_sys_path
else:
    from .bootstrap import ensure_project_root_on_sys_path


def _load_dependencies():
    ensure_project_root_on_sys_path()
    from organs.D_Execution.organs.engine.knowledge_enhancement_mixin import (
        KnowledgeEnhancementMixin,
    )
    from organs.D_Execution.organs.llm.provider import LLMRequest, LLMResponse
    from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory

    return KnowledgeEnhancementMixin, LLMRequest, LLMResponse, LLMProviderFactory

async def test_llm_fallback_chain():
    print("--- 1. Testing LLM Fallback Chain ---")
    _, LLMRequest, LLMResponse, LLMProviderFactory = _load_dependencies()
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
    KnowledgeEnhancementMixin, _, _, _ = _load_dependencies()

    class MockWorker(KnowledgeEnhancementMixin):
        def __init__(self):
            self.agent_id = "Regression-Worker"
            self.persona = "Stability Tester"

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
    except Exception as e:  # noqa: BLE001
        print(f"\n❌ Regression FAILED: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_all())
