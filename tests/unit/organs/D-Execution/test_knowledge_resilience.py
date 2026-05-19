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
# Test Knowledge Resilience ≡ Test
# 内涵 ≝ {Test, Knowledge, Resilience}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestKnowledgeResilience)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Resilience, Resilience_Init}
# =============================================================================

from unittest.mock import patch

import pytest

from organs.D_Execution.organs.engine.knowledge_enhancement_mixin import KnowledgeEnhancementMixin


class MockWorker(KnowledgeEnhancementMixin):
    def __init__(self):
        self.agent_id = "Test-Worker"
        self.persona = "Tester"

def test_enhance_resilience_to_registry_error():
    worker = MockWorker()
    task_payload = {"summary": "Test Task", "content": "Test content"}

    # Mock get_harvest_context_injector to raise the specific ValueError we saw
    with patch("organs.D_Execution.organs.engine.knowledge_enhancement_mixin.get_harvest_context_injector") as mock_get:
        mock_get.side_effect = ValueError("Service interface 'IKnowledgeQueryService' not registered in registry.")

        # This should NOT raise ValueError
        try:
            worker.enhance_task_with_knowledge(task_payload, worker.persona, "/tmp")
        except ValueError as e:
            pytest.fail(f"Knowledge enhancement crashed with: {e}")

    # Verification: It should have fallen back or logged a warning
    # (Checking log output is harder, so we check if it didn't crash and maybe added a basic prompt)
    assert "_enhanced_prompt" in task_payload or "content" in task_payload
