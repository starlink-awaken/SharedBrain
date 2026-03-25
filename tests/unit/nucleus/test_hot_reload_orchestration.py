"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
import os
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
import pytest
from nucleus.Z_Microkernel.mesh.routing.uri_router import Router

@pytest.mark.asyncio
async def test_uri_routing_to_hot_reload():
    """Verify that bos://sys/hot-reload is registered and triggers HotLoader."""
    # We expect a handler to be registered in Phase 2
    from nucleus.Z_Microkernel.mesh.routing.uri_router import Router
    
    # Try to resolve the URI
    try:
        handler = await Router.resolve_async("bos://sys/hot-reload")
        assert handler is not None
    except KeyError:
        pytest.fail("BOS-URI 'bos://sys/hot-reload' not registered.")

@pytest.mark.asyncio
async def test_fswatcher_triggers_reload(tmp_path):
    """Verify that FSWatcher detects file changes and triggers reload."""
    from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
    from nucleus.Z_Microkernel.infrastructure.fs_watcher import FSWatcher
        
    mock_loader = MagicMock(spec=HotLoader)
    mock_loader.safe_reload = AsyncMock(return_value=True)
    
    watcher = FSWatcher(path=str(tmp_path), loader=mock_loader, interval=0.1)
    
    # Start watcher
    watcher.start()
    
    try:
        # Initial scan baseline established inside start()
        await asyncio.sleep(0.2) 

        # Create a file in the watched path
        test_file = tmp_path / "test_mod.py"
        test_file.write_text("X = 1")
        
        # Force mtime update to bypass filesystem resolution issues
        os.utime(test_file, (os.path.getatime(test_file) + 10, os.path.getmtime(test_file) + 10))
        
        # Wait for watcher to trigger (async)
        await asyncio.sleep(0.5) 
        
        # Verify reload was called
        assert mock_loader.safe_reload.called
    finally:
        watcher.stop()
