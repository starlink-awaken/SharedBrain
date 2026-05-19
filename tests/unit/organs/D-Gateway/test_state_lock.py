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
# Test State Lock ≡ Test
# 内涵 ≝ {Test, State, Lock}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestStateLock)}
# 功能 ⊢ {Test_State, State_Lock, Lock_Init}
# =============================================================================

from unittest.mock import AsyncMock

import pytest

from organs.D_Gateway.organs.state_lock import DHTStateLock


@pytest.fixture
def mock_dht():
    # Mock DHT node
    dht = AsyncMock()
    # In-memory storage for mock
    dht._store = {}

    async def mock_get(key):
        return dht._store.get(key)

    async def mock_set(key, val):
        dht._store[key] = val
        return True

    dht.get = mock_get
    dht.set = mock_set
    return dht

@pytest.fixture
def state_lock(mock_dht):
    return DHTStateLock(dht=mock_dht)

@pytest.mark.asyncio
async def test_acquire_and_release_lock(state_lock):
    """Verify basic lock lifecycle."""
    lock_id = "tx-123"
    owner = "node-alpha"

    # 1. Acquire
    success = await state_lock.acquire(lock_id, owner, ttl=1.0)
    assert success is True

    # 2. Verify held
    assert await state_lock.is_locked(lock_id) is True

    # 3. Release
    await state_lock.release(lock_id, owner)
    assert await state_lock.is_locked(lock_id) is False

@pytest.mark.asyncio
async def test_prevent_concurrent_acquisition(state_lock):
    """Verify that only one owner can hold the lock."""
    lock_id = "tx-concurrent"

    # Alpha acquires
    await state_lock.acquire(lock_id, "node-alpha")

    # Beta tries to acquire -> Should fail
    success_beta = await state_lock.acquire(lock_id, "node-beta")
    assert success_beta is False

@pytest.mark.asyncio
async def test_lock_timeout(state_lock, mock_dht):
    """Verify that lock expires based on TTL."""
    lock_id = "tx-timeout"
    # Inject an expired lock into DHT
    import time
    mock_dht._store[f"lock:{lock_id}"] = {
        "owner": "node-alpha",
        "expires_at": time.time() - 10.0 # Expired 10s ago
    }

    # New acquisition should succeed
    success = await state_lock.acquire(lock_id, "node-beta")
    assert success is True
