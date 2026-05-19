from __future__ import annotations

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
# Test Concurrent Exception Governance ≡ Test
# 内涵 ≝ {Test, Concurrent, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConcurrentExceptionGovernance)}
# 功能 ⊢ {Test_Concurrent, Concurrent_Exception, Exception_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

import pytest

from organs.D_Harvest.utils.concurrent import ConcurrencyManager


class ExternalConcurrentError(RuntimeError):
    """RuntimeError raised by an external concurrent operation."""


@pytest.mark.asyncio
async def test_concurrency_manager_execute_propagates_external_runtime_error() -> None:
    manager = ConcurrencyManager(max_concurrent=2)

    async def external_error_operation(_source_id: str) -> str:
        raise ExternalConcurrentError("external execute boom")

    with pytest.raises(ExternalConcurrentError, match="external execute boom"):
        await manager.execute(external_error_operation, "test-source")


@pytest.mark.asyncio
async def test_concurrency_manager_execute_batch_propagates_external_runtime_error() -> None:
    manager = ConcurrencyManager(max_concurrent=2)

    async def external_error_operation(source_id: str) -> str:
        if source_id == "bad-source":
            raise ExternalConcurrentError("external batch boom")
        return f"result-{source_id}"

    with pytest.raises(ExternalConcurrentError, match="external batch boom"):
        await manager.execute_batch(external_error_operation, ["good-source", "bad-source"])


@pytest.mark.asyncio
async def test_concurrency_manager_execute_with_taskgroup_propagates_external_runtime_error() -> (
    None
):
    manager = ConcurrencyManager(max_concurrent=2)

    async def external_error_operation(source_id: str) -> str:
        if source_id == "bad-source":
            raise ExternalConcurrentError("external taskgroup boom")
        return f"result-{source_id}"

    with pytest.raises(ExceptionGroup) as exc_info:
        await manager.execute_with_taskgroup(
            external_error_operation,
            ["good-source", "bad-source"],
        )

    assert any(
        isinstance(exc, ExternalConcurrentError) and str(exc) == "external taskgroup boom"
        for exc in exc_info.value.exceptions
    )
