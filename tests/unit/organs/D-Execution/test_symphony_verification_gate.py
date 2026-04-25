import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch
from organs.D_Execution.organs.symphony_protocol_runner import SymphonyProtocolRunner
from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState

class TestSymphonyVerificationGate:
    @pytest.fixture
    def mock_orchestrator(self):
        orch = MagicMock()
        orch._store = MagicMock()
        orch._master_worker = "W-SYSTEM-PROXY"
        orch._inject_harvest_knowledge = AsyncMock(side_effect=lambda v, i, c: c)
        orch._recruit_symphony_master = MagicMock(return_value="W-SYSTEM-PROXY")
        orch._master_approve = AsyncMock(return_value=True)
        # Mock methods for phases
        orch._phase_anchoring = AsyncMock()
        orch._phase_scaffolding = AsyncMock()
        orch._phase_implementation = AsyncMock()
        orch._phase_polishing = AsyncMock()
        orch.checkpoint_vision = MagicMock()
        return orch

    @pytest.mark.asyncio
    async def test_implementation_waits_for_physical_output(self, mock_orchestrator):
        # Setup vision record
        vision_id = "VIS-TEST"
        vision_record = TaskRecord(task_id=vision_id, intent="Test", task_type="vision")
        # Start at IMPLEMENTATION phase
        vision_record.metadata = {"current_phase": "IMPLEMENTATION"}
        mock_orchestrator._store.get.return_value = vision_record
        
        # Mock store.fetch_one calls:
        # 1. total count -> 1
        # 2. done count -> 1
        # 3. evidence count -> 0 (First check fails)
        # 4. total count -> 1
        # 5. done count -> 1
        # 6. evidence count -> 1 (Second check succeeds)
        mock_orchestrator._store.fetch_one.side_effect = [
            (1,), (1,), (0,), # First iteration: failed gate
            (1,), (1,), (1,), # Second iteration: passed gate
        ]
        
        runner = SymphonyProtocolRunner(mock_orchestrator)
        
        with patch("asyncio.sleep", AsyncMock()) as mock_sleep:
            await runner.execute(vision_id)
            
        # Verify that it waited (slept at least twice)
        assert mock_sleep.call_count >= 2
        # Verify that it proceeded to polishing checkpoint
        # checkpoint_vision(vision_id, "POLISHING", context)
        # and then finished and checkointed COMPLETED
        mock_orchestrator.checkpoint_vision.assert_any_call(vision_id, "POLISHING", {})
