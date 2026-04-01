# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---
from __future__ import annotations

"""
Test source-level locking functionality
"""
import asyncio
import sys
from pathlib import Path

# Add parent directories to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from organs.D_Harvest.sources.lock import SourceLock


async def test_source_lock():
    """Test basic lock acquire and release"""
    lock = SourceLock()

    # Test acquire
    result1 = await lock.acquire("test-source-1", "holder-1")
    assert result1.acquired, f"Failed to acquire lock: {result1.error}"
    print(f"✅ Lock acquired: {result1.lock_id}")

    # Test is_locked
    is_locked = await lock.is_locked("test-source-1")
    assert is_locked, "Source should be locked"
    print("✅ Source is locked")

    # Test concurrent acquisition (should fail)
    result2 = await lock.acquire("test-source-1", "holder-2")
    assert not result2.acquired, "Should not acquire locked source"
    print(f"✅ Concurrent acquisition blocked: {result2.error}")

    # Test release
    released = await lock.release("test-source-1", "holder-1")
    assert released, "Failed to release lock"
    print("✅ Lock released")

    # Test is_locked after release
    is_locked = await lock.is_locked("test-source-1")
    assert not is_locked, "Source should be unlocked"
    print("✅ Source is unlocked")

    # Test re-acquire after release
    result3 = await lock.acquire("test-source-1", "holder-3")
    assert result3.acquired, "Should acquire after release"
    print("✅ Re-acquired after release")

    # Cleanup
    await lock.release("test-source-1", "holder-3")

    print("\n✅ All source lock tests passed!")


if __name__ == "__main__":
    asyncio.run(test_source_lock())
