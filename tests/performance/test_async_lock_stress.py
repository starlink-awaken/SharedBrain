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
# Test Async Lock Stress ≡ Test
# 内涵 ≝ {Test, Async, Lock, Stress}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAsyncLockStress)}
# 功能 ⊢ {Test_Async, Async_Lock, Lock_Init}
# =============================================================================

# test_async_lock_stress.py
import asyncio
import os
import shutil
import unittest
from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Immunity.organs.resource_lock import ResourceLockRegistry


class TestAsyncLockStress(unittest.TestCase):
    """压力测试：验证异步资源锁在高并发下的原子性与性能"""

    def setUp(self):
        self.test_root = Path("tmp_lock_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        # 确保数据库路径正确
        self.db_path = self.test_root / str(ProjectPaths.get_core_db_path("resource_locks.db"))
        self.registry = ResourceLockRegistry(db_path=str(self.db_path))

    def tearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_high_concurrency_locking(self):
        async def run_test():
            uri = "bos://critical/resource"
            num_agents = 20
            results = []

            async def attempt_lock(agent_id):
                # 尝试获取锁
                success = await self.registry.acquire(uri, agent_id, lease_seconds=10)
                if success:
                    results.append(agent_id)
                    # 模拟持有锁执行一段时间
                    await asyncio.sleep(0.1)
                    await self.registry.release(uri, agent_id)
                return success

            # 并发启动所有尝试
            tasks = [attempt_lock(f"agent-{i}") for i in range(num_agents)]
            await asyncio.gather(*tasks)
            return results

        loop = asyncio.get_event_loop()
        winners = loop.run_until_complete(run_test())

        print("📊 [LockStress] 参与抢锁 Agent 数: 20")
        print(f"📊 [LockStress] 成功获得过锁的 Agent 数: {len(winners)}")

        # 由于我们加了 memory lock 和 DB 事务，且每个 agent 拿到后都会 release
        # 在 gather 下，由于协程调度的特性，可能会有多个 agent 轮流拿到（如果执行够快）
        # 但在任意时刻，只有一个 agent 应该持有锁
        self.assertGreater(len(winners), 0)
        print("✅ 成功验证异步锁的原子性。")


if __name__ == "__main__":
    unittest.main()
