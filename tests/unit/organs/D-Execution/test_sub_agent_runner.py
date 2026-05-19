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
# Test Sub Agent Runner ≡ Test
# 内涵 ≝ {Test, Sub, Agent, Runner}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSubAgentRunner)}
# 功能 ⊢ {Test_Sub, Sub_Agent, Agent_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Execution.organs.sub_agent_runner import SubAgentRunner


@pytest.mark.asyncio
async def test_parallel_dispatch_logic():
    """Verify that multiple sub-tasks are dispatched in parallel."""
    # This will be implemented in Phase 2
    try:
        from organs.D_Execution.organs.sub_agent_runner import SubAgentRunner
    except ImportError:
        pytest.fail("SubAgentRunner not implemented.")

    runner = SubAgentRunner()

    tasks = [
        {"id": "t1", "tool_id": "test-tool", "action": "A", "params": {}},
        {"id": "t2", "tool_id": "test-tool", "action": "B", "params": {}}
    ]

    # Mock ToolDispatcher
    with patch("organs.D_Execution.organs.tool_dispatcher.ToolDispatcher.call",
               new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"status": "success"}

        results = await runner.run_batch(tasks)

        assert len(results) == 2
        assert mock_call.call_count == 2

@pytest.mark.asyncio
async def test_least_privilege_context_injection():
    """Verify that sub-agents receive restricted context."""
    runner = SubAgentRunner()

    full_context = {"secrets": "123", "public": "abc"}
    restricted_keys = ["public"]

    # Mock dispatcher to capture passed context
    with patch("organs.D_Execution.organs.tool_dispatcher.ToolDispatcher.call",
               new_callable=AsyncMock) as mock_call:

        await runner.run_task(
            {"tool_id": "test-tool", "action": "TEST"},
            context=full_context,
            allowed_keys=restricted_keys,
        )

        _, kwargs = mock_call.call_args
        passed_context = kwargs.get("context", {})
        assert "public" in passed_context
        assert "secrets" not in passed_context


@pytest.mark.asyncio
async def test_run_batch_forwards_allowed_keys():
    """Verify that run_batch forwards allowed_keys to every task."""
    runner = SubAgentRunner()
    runner.run_task = AsyncMock(return_value={"status": "success"})  # type: ignore[method-assign]

    tasks = [
        {"id": "t1", "tool_id": "test-tool", "action": "A", "params": {}},
        {"id": "t2", "tool_id": "test-tool", "action": "B", "params": {}},
    ]

    await runner.run_batch(tasks, context={"public": "abc", "secret": "xyz"}, allowed_keys=["public"])

    assert runner.run_task.await_count == 2
    for call in runner.run_task.await_args_list:
        assert call.kwargs["allowed_keys"] == ["public"]
