# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
from __future__ import annotations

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
async def test_concurrency_manager_execute_with_taskgroup_propagates_external_runtime_error() -> None:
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
        isinstance(exc, ExternalConcurrentError)
        and str(exc) == "external taskgroup boom"
        for exc in exc_info.value.exceptions
    )
