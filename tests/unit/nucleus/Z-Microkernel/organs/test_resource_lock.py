"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Lock_Test ≡ System_Integrity_Check
# 内涵 ≝ {Concurrency, Mutual_Exclusion, Lease_Lifecycle}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, ResourceLock)}
# 功能 ⊢ {ValidateLockAcquisition, ValidateLockContention, ValidateLeaseExpiry}
# =============================================================================
import asyncio
import os
import sys
import time
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))

from resource_lock import ResourceLockRegistry


class TestResourceLock(unittest.TestCase):
    def _cleanup_db_files(self) -> None:
        """删除 SQLite 主库文件及 WAL/SHM 辅助文件，防止跨测试文件泄漏。"""
        for suffix in ("", "-wal", "-shm"):
            path = self.db_path + suffix
            if os.path.exists(path):
                os.remove(path)

    def setUp(self):
        self.db_path = "/tmp/test_resource_lock.db"
        self._cleanup_db_files()
        self.registry = ResourceLockRegistry(db_path=self.db_path)

    def tearDown(self):
        self._cleanup_db_files()

    def test_acquire_lock_success(self):
        """测试正常获取锁"""
        success = asyncio.run(self.registry.acquire("bos://execution/orchestrator", "agent-1", lease_seconds=10))
        self.assertTrue(success)

        # 验证锁确实在 DB 中
        lock_info = self.registry.get_lock("bos://execution/orchestrator")
        self.assertEqual(lock_info["agent_id"], "agent-1")

    def test_acquire_lock_contention(self):
        """测试锁竞争"""
        asyncio.run(self.registry.acquire("bos://memory/LTM", "agent-1", lease_seconds=10))

        # 另一个 agent 尝试获取同一个资源的锁，应该失败
        success = asyncio.run(self.registry.acquire("bos://memory/LTM", "agent-2", lease_seconds=10))
        self.assertFalse(success)

    def test_acquire_expired_lock(self):
        """测试过期锁的自动回收与重新获取"""
        # 获取一个只有 1 秒的锁
        asyncio.run(self.registry.acquire("bos://economy/ledger", "agent-1", lease_seconds=1))

        # 等待过期
        time.sleep(1.1)

        # 另一个 agent 应该能拿到锁
        success = asyncio.run(self.registry.acquire("bos://economy/ledger", "agent-2", lease_seconds=10))
        self.assertTrue(success)

        lock_info = self.registry.get_lock("bos://economy/ledger")
        self.assertEqual(lock_info["agent_id"], "agent-2")

    def test_release_lock(self):
        """测试释放锁"""
        uri = "bos://immunity/guard"
        asyncio.run(self.registry.acquire(uri, "agent-1"))

        success = asyncio.run(self.registry.release(uri, "agent-1"))
        self.assertTrue(success)

        self.assertIsNone(self.registry.get_lock(uri))

    def test_release_lock_unauthorized(self):
        """测试释放不属于自己的锁（应该失败）"""
        uri = "bos://genesis/engine"
        asyncio.run(self.registry.acquire(uri, "agent-1"))

        success = asyncio.run(self.registry.release(uri, "agent-2"))
        self.assertFalse(success)

        # 锁应该仍然存在
        self.assertIsNotNone(self.registry.get_lock(uri))

    def test_acquire_reentry_renewal(self):
        """测试锁的重入与续约"""
        uri = "bos://test/reentry"
        asyncio.run(self.registry.acquire(uri, "agent-1", lease_seconds=10))

        # 同一个 agent 再次获取，应该成功且更新过期时间
        success = asyncio.run(self.registry.acquire(uri, "agent-1", lease_seconds=20))
        self.assertTrue(success)

        lock_info = self.registry.get_lock(uri)
        # 验证过期时间大约在 20 秒后
        self.assertTrue(lock_info["expires_at"] > time.time() + 15)

    def test_validate_internal_state(self):
        """测试自检逻辑"""
        self.assertTrue(self.registry.validate_internal_state())

    def test_get_lock_nonexistent(self):
        """测试获取不存在资源的锁"""
        self.assertIsNone(self.registry.get_lock("bos://nonexistent"))

    def test_release_nonexistent(self):
        """测试释放不存在资源的锁"""
        success = asyncio.run(self.registry.release("bos://nothing", "any-agent"))
        self.assertTrue(success)


if __name__ == "__main__":
    unittest.main()
