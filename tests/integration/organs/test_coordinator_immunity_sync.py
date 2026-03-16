import pytest
from unittest.mock import MagicMock, patch
from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator
from organs.D_Immunity.organs.trace_analyzer import analyzer

@pytest.mark.asyncio
async def test_coordinator_calls_trace_analyzer():
    # Reset analyzer state
    analyzer._history.clear()
    analyzer._quarantined.clear()
    
    # Mock dependencies to avoid full system boot
    mock_orchestrator = MagicMock()
    mock_dispatcher = MagicMock()
    
    # Initialize coordinator with mocks
    coord = ExecutionCoordinator(agent_orchestrator=mock_orchestrator, tool_dispatcher=mock_dispatcher)
    
    # Define a test URI with a trace ID
    test_trace_id = "test-subscription-trace"
    test_uri = f"bos://execution/status?trace_id={test_trace_id}"
    
    # Mock the handler
    with patch.object(coord, "_handle_execution_call", return_value={"status": "success"}) as mock_handler:
        # Call the coordinator
        await coord.call(test_uri)
        
        # Verify handler was called
        mock_handler.assert_called_once()
        
        # Verify TraceAnalyzer recorded the call
        # It should have 1 record for the trace_id
        assert test_trace_id in analyzer._history
        assert len(analyzer._history[test_trace_id]) == 1
