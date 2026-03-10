import pytest
import asyncio
from unittest.mock import MagicMock, patch
from organs.D_Memory.organs.unified_memory_api import UnifiedMemoryAPI

@pytest.mark.asyncio
async def test_agent_conflict_resolution_flow():
    """
    Simulates an Agent resolving a conflict by forgetting an old fact.
    """
    mock_holo = MagicMock()
    mock_holo.forget = MagicMock(return_value=True)
    
    api = UnifiedMemoryAPI(holo_memory=mock_holo)
    
    # 1. Agent detects a conflict (Simulated)
    # Fact 1: "User likes Python" (Existing)
    # Fact 2: "User now prefers Rust" (New input)
    
    # 2. Agent decides to forget Fact 1
    success = await api.forget("user_preference_python")
    
    # 3. Verify tool call
    assert success is True
    mock_holo.forget.assert_called_once_with("user_preference_python")
    
    # 4. Agent stores new Fact
    await api.store("user_preference_rust", "The user prefers Rust.", importance=0.9)
    mock_holo.write.assert_called_once()
    args, kwargs = mock_holo.write.call_args
    assert kwargs['key'] == "user_preference_rust"
