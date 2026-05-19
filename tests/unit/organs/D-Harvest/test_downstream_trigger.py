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
# Test Downstream Trigger ≡ Test
# 内涵 ≝ {Test, Downstream, Trigger}
# 外延 ≝ {e | e ∈ D-Harvest ∧ implements(e, TestDownstreamTrigger)}
# 功能 ⊢ {Test_Downstream, Downstream_Trigger, Trigger_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import logging
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from organs.D_Harvest.integration import downstream_trigger


@pytest.mark.asyncio
async def test_trigger_downstream_processing_logs_supported_errors(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.WARNING)

    with patch.object(
        downstream_trigger,
        "_process_downstream_async",
        AsyncMock(side_effect=RuntimeError("planned failure")),
    ):
        await downstream_trigger.trigger_downstream_processing(Path("docs/docs/knowledge/test.md"))

    assert "Downstream processing failed for docs/docs/knowledge/test.md: planned failure" in caplog.text


@pytest.mark.asyncio
async def test_trigger_downstream_processing_propagates_unexpected_errors() -> None:
    with patch.object(
        downstream_trigger,
        "_process_downstream_async",
        AsyncMock(side_effect=LookupError("unexpected failure")),
    ):
        with pytest.raises(LookupError, match="unexpected failure"):
            await downstream_trigger.trigger_downstream_processing(Path("docs/docs/knowledge/test.md"))
