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
# Test Source Lock ≡ Test
# 内涵 ≝ {Test, Source, Lock}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestSourceLock)}
# 功能 ⊢ {Test_Source, Source_Lock, Lock_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
Test source-level locking functionality
"""
import asyncio

from tests.unit.bootstrap import ensure_project_root_on_sys_path

# Add parent directories to path
ensure_project_root_on_sys_path()

from organs.D_Harvest.sources.lock import SourceLock


async def test_source_lock() -> None:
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
