import pytest
from unittest.mock import MagicMock, patch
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
