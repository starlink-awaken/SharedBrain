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
# Test Isolated Process Runner ≡ Test
# 内涵 ≝ {Test, Isolated, Process, Runner}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestIsolatedProcessRunner)}
# 功能 ⊢ {Test_Isolated, Isolated_Process, Process_Init}
# =============================================================================

import os
from concurrent.futures.process import BrokenProcessPool

import pytest

from organs.D_Execution.organs.isolated_process_runner import IsolatedProcessRunner


# Top-level functions for pickling compatibility
async def get_pid_task():
    import os
    return os.getpid()

async def check_context_task(ctx):
    return ctx["nest"]["a"] == 1

@pytest.fixture
def runner():
    return IsolatedProcessRunner()

@pytest.mark.asyncio
async def test_process_isolation_pid(runner):
    """Verify that the task runs in a different process ID."""
    main_pid = os.getpid()

    # We expect the runner to execute the task in a separate process
    task_pid = await runner.run_isolated(get_pid_task)

    assert task_pid != main_pid
    assert task_pid > 0

@pytest.mark.asyncio
async def test_serialization_of_context(runner):
    """Verify that context data is correctly passed to the isolated process."""
    context = {"key": "value", "nest": {"a": 1}}

    result = await runner.run_isolated(check_context_task, context)
    assert result is True

def sync_task(val):
    return val * 2

@pytest.mark.asyncio
async def test_run_sync_task_isolated(runner):
    """Verify that a synchronous task can also run in the isolated process."""
    result = await runner.run_isolated(sync_task, 21)
    assert result == 42

def test_shutdown_logic(runner):
    """Verify that shutdown can be called."""
    runner.shutdown()
    # After shutdown, submitting should raise RuntimeError (Standard behavior)
    with pytest.raises((RuntimeError, BrokenProcessPool)):  # ProcessPoolExecutor raises broken process pool or similar
        import asyncio
        asyncio.run(runner.run_isolated(sync_task, 1))
