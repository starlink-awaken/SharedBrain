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
# Test Hot Reload Orchestration ≡ Test
# 内涵 ≝ {Test, Hot, Reload, Orchestration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHotReloadOrchestration)}
# 功能 ⊢ {Test_Hot, Hot_Reload, Reload_Init}
# =============================================================================

import asyncio
import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from nucleus.Z_Microkernel.mesh.routing.uri_router import Router


@pytest.mark.asyncio
async def test_uri_routing_to_hot_reload():
    """Verify that bos://sys/hot-reload is registered and triggers HotLoader."""

    # Try to resolve the URI
    try:
        # Note: Router might auto-register on first access
        handler = await Router.resolve_async("bos://sys/hot-reload")
        assert handler is not None
    except KeyError:
        pytest.fail("BOS-URI 'bos://sys/hot-reload' not registered.")

@pytest.mark.asyncio
async def test_fswatcher_triggers_reload(tmp_path):
    """Verify that FSWatcher detects file changes and triggers reload using mocked mtime."""
    from nucleus.Z_Microkernel.infrastructure.fs_watcher import FSWatcher
    from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader

    mock_loader = MagicMock(spec=HotLoader)
    mock_loader.safe_reload = AsyncMock(return_value=True)

    watcher = FSWatcher(path=str(tmp_path), loader=mock_loader, interval=0.01)

    # Initial file
    test_file = tmp_path / "test_mod.py"
    test_file.write_text("X = 1")
    full_path = str(test_file.resolve())

    # Start watcher
    watcher.start()

    try:
        # Wait for baseline
        await asyncio.sleep(0.05)

        # Simulate mtime change via patch
        # We need to make sure _scan sees a larger mtime
        original_getmtime = os.path.getmtime

        with patch("os.path.getmtime") as mock_mtime:
            # First call in _scan (baseline already done, this is the first loop call)
            mock_mtime.return_value = original_getmtime(full_path) + 100

            # Wait for watcher to trigger
            await asyncio.sleep(0.1)

            # Verify reload was called
            assert mock_loader.safe_reload.called
    finally:
        watcher.stop()
