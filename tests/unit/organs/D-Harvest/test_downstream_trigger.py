# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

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
