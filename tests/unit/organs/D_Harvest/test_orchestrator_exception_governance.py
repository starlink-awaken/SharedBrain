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
# Test Orchestrator Exception Governance ≡ Test
# 内涵 ≝ {Test, Orchestrator, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOrchestratorExceptionGovernance)}
# 功能 ⊢ {Test_Orchestrator, Orchestrator_Exception, Exception_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Harvest.orchestrator import HarvestOrchestrator, HarvestResult


class ExternalHarvestRetryError(RuntimeError):
    """Runtime error raised by an external retry dependency."""


class ExternalProgressCallbackError(RuntimeError):
    """Runtime error raised by an external progress callback."""


class ExternalBatchExecutionError(RuntimeError):
    """Runtime error raised by an external batch executor."""


class ExternalBatchTimeoutError(TimeoutError):
    """Timeout error raised by an external batch executor."""


SupportedHarvestRetryError = type(
    "SupportedHarvestRetryError",
    (RuntimeError,),
    {"__module__": "organs.D_Harvest.testing"},
)


@pytest.fixture
def orchestrator(tmp_path: pytest.TempPathFactory) -> HarvestOrchestrator:
    source_registry = MagicMock()
    source_registry.get_source.return_value = SimpleNamespace(type="web", config={})
    extractor = MagicMock()
    quality_gate = MagicMock()

    orchestrator = HarvestOrchestrator(
        source_registry=source_registry,
        content_extractor=extractor,
        quality_gate=quality_gate,
        checkpoint_dir=tmp_path / "checkpoints",
    )
    orchestrator.rate_limiter.check_limit = AsyncMock(return_value=True)
    return orchestrator


@pytest.mark.asyncio
async def test_harvest_cycle_propagates_external_retry_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    orchestrator.retry_executor.execute_with_retry = AsyncMock(
        side_effect=ExternalHarvestRetryError("retry boom")
    )

    with (
        patch.object(orchestrator, "_get_connector", return_value=MagicMock()),
        pytest.raises(ExternalHarvestRetryError, match="retry boom"),
    ):
        await orchestrator.harvest_cycle("source-1")


@pytest.mark.asyncio
async def test_harvest_cycle_wraps_supported_domain_retry_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    orchestrator.retry_executor.execute_with_retry = AsyncMock(
        side_effect=SupportedHarvestRetryError("supported retry boom")
    )

    with patch.object(orchestrator, "_get_connector", return_value=MagicMock()):
        result = await orchestrator.harvest_cycle("source-1")

    assert result.success is False
    assert result.error == "system: supported retry boom"
    assert result.error_type == "permanent"


@pytest.mark.asyncio
async def test_harvest_multiple_propagates_external_progress_callback_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    progress_callback = MagicMock(side_effect=ExternalProgressCallbackError("callback boom"))

    with (
        patch.object(
            orchestrator,
            "harvest_cycle",
            new=AsyncMock(return_value=HarvestResult(success=True, items_count=1)),
        ),
        pytest.raises(ExternalProgressCallbackError, match="callback boom"),
    ):
        await orchestrator.harvest_multiple(["source-1"], progress_callback=progress_callback)


@pytest.mark.asyncio
async def test_harvest_multiple_continues_on_supported_progress_callback_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    progress_callback = MagicMock(side_effect=ValueError("progress builtin boom"))

    with patch.object(
        orchestrator,
        "harvest_cycle",
        new=AsyncMock(return_value=HarvestResult(success=True, items_count=1)),
    ):
        results = await orchestrator.harvest_multiple(
            ["source-1"],
            progress_callback=progress_callback,
        )

    assert results["source-1"].success is True


@pytest.mark.asyncio
async def test_harvest_multiple_propagates_external_batch_execution_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    with (
        patch(
            "organs.D_Harvest.utils.concurrent.ConcurrencyManager.execute_batch",
            new=AsyncMock(side_effect=ExternalBatchExecutionError("batch boom")),
        ),
        pytest.raises(ExternalBatchExecutionError, match="batch boom"),
    ):
        await orchestrator.harvest_multiple(["source-1"])


@pytest.mark.asyncio
async def test_harvest_multiple_propagates_external_batch_timeout_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    with (
        patch(
            "organs.D_Harvest.utils.concurrent.ConcurrencyManager.execute_batch",
            new=AsyncMock(side_effect=ExternalBatchTimeoutError("batch timeout boom")),
        ),
        pytest.raises(ExternalBatchTimeoutError, match="batch timeout boom"),
    ):
        await orchestrator.harvest_multiple(["source-1"])


@pytest.mark.asyncio
async def test_harvest_multiple_wraps_supported_batch_execution_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    with patch(
        "organs.D_Harvest.utils.concurrent.ConcurrencyManager.execute_batch",
        new=AsyncMock(side_effect=RuntimeError("batch builtin boom")),
    ):
        results = await orchestrator.harvest_multiple(["source-1", "source-2"])

    assert results["source-1"].success is False
    assert results["source-1"].error == "Batch execution failed: batch builtin boom"
    assert results["source-1"].error_type == "batch_error"
    assert results["source-2"].success is False
    assert results["source-2"].error == "Batch execution failed: batch builtin boom"
    assert results["source-2"].error_type == "batch_error"


@pytest.mark.asyncio
async def test_harvest_multiple_wraps_supported_batch_timeout_error(
    orchestrator: HarvestOrchestrator,
) -> None:
    with patch(
        "organs.D_Harvest.utils.concurrent.ConcurrencyManager.execute_batch",
        new=AsyncMock(side_effect=TimeoutError("batch timeout builtin boom")),
    ):
        results = await orchestrator.harvest_multiple(
            ["source-1", "source-2"],
            batch_timeout=5.0,
        )

    assert results["source-1"].success is False
    assert results["source-1"].error == "Batch timeout after 5.0s"
    assert results["source-1"].error_type == "timeout"
    assert results["source-2"].success is False
    assert results["source-2"].error == "Batch timeout after 5.0s"
    assert results["source-2"].error_type == "timeout"
