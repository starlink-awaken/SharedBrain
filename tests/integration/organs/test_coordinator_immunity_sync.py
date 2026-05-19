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
# Test Coordinator Immunity Sync ≡ Test
# 内涵 ≝ {Test, Coordinator, Immunity, Sync}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCoordinatorImmunitySync)}
# 功能 ⊢ {Test_Coordinator, Coordinator_Immunity, Immunity_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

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
    coord = ExecutionCoordinator(
        agent_orchestrator=mock_orchestrator, tool_dispatcher=mock_dispatcher
    )

    # Define a test URI with a trace ID
    test_trace_id = "test-subscription-trace"
    test_uri = f"bos://execution/status?trace_id={test_trace_id}"

    # Mock the domain router to avoid full system boot
    with patch.object(
        coord._router, "route", new_callable=AsyncMock, return_value={"status": "success"}
    ) as mock_handler:
        # Call the coordinator
        await coord.call(test_uri)

        # Verify handler was called (route is also called for economy ledger)
        assert mock_handler.call_count >= 1

        # Verify TraceAnalyzer recorded the call
        # It should have 1 record for the trace_id
        assert test_trace_id in analyzer._history
        assert len(analyzer._history[test_trace_id]) == 1


@pytest.mark.asyncio
async def test_coordinator_recursion_depth():
    # Reset analyzer state
    analyzer._history.clear()
    analyzer._quarantined.clear()
    analyzer.max_depth = 3  # Set a low threshold for testing

    mock_orchestrator = MagicMock()
    mock_dispatcher = MagicMock()
    coord = ExecutionCoordinator(
        agent_orchestrator=mock_orchestrator, tool_dispatcher=mock_dispatcher
    )

    trace_id = "recursion-trace"

    # Mock the domain router for all calls to avoid full system boot
    with patch.object(
        coord._router, "route", new_callable=AsyncMock, return_value={"status": "success"}
    ):
        # 1. Normal call at depth 0
        await coord.call(f"bos://execution/status?trace_id={trace_id}")
        assert analyzer.is_quarantined(trace_id) is False

        # 2. Subtask spawn increments depth

        # Depth becomes 1
        await coord.call(f"bos://execution/task/spawn?trace_id={trace_id}", params={"_depth": 0})
        assert analyzer.is_quarantined(trace_id) is False

        # Depth becomes 2
        await coord.call(f"bos://execution/task/spawn?trace_id={trace_id}", params={"_depth": 1})
        assert analyzer.is_quarantined(trace_id) is False

        # Depth becomes 3 (limit is 3, so this should be the last allowed if we check BEFORE increment, or first blocked if check AFTER)
        # TraceAnalyzer check: if depth > self.max_depth: return False.
        # Current implementation in Coordinator: depth increments then calls record_call.
        # So if depth was 3, it becomes 4, and record_call(metadata={"depth": 4}) returns False.

        await coord.call(f"bos://execution/task/spawn?trace_id={trace_id}", params={"_depth": 3})
        assert analyzer.is_quarantined(trace_id) is True
