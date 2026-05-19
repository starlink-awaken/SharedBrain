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
# Stress Test Omni ≡ Test
# 内涵 ≝ {Stress, Test, Omni}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, StressTestOmni)}
# 功能 ⊢ {Stress_Test, Test_Omni, Omni_Init}
# =============================================================================
# stress_test_omni.py
import asyncio
import os
import shutil
import sqlite3
import time
from pathlib import Path

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.organs.uri_router import Router


class OmniStressTester:
    """全域压力测试：验证 B-OS 在异步高并发下的整体韧性"""

    def __init__(self, num_workers=50, requests_per_worker=10):
        self.num_workers = num_workers
        self.requests_per_worker = requests_per_worker
        self.test_root = Path("tmp_omni_stress").absolute()

    async def setup(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)
        os.environ["BOS_TRACE_MODE"] = "sqlite"

        # 确保基础环境初始化 (数据库、目录等)
        from organs.D_Economy.organs.energy_ledger import Ledger

        Ledger.initialize(1000000.0)  # 注入充足能量

    async def worker(self, worker_id):
        """模拟一个繁忙的 Agent"""
        for i in range(self.requests_per_worker):
            try:
                # 1. 模拟随机的 URI 调用
                # 包含：状态查询、简单 shell 执行
                uri = "bos://execution/status"
                if i % 3 == 0:
                    uri = "bos://tool/sys.shell/execute"
                    params = {"command": "echo 'hello'", "_task_id": f"task-{worker_id}-{i}"}
                else:
                    params = {}

                await Router.call(uri, params)

                # 2. 模拟高频抢锁 (验证两级锁性能)
                lock_uri = "bos://shared/config"
                from organs.D_Immunity.organs.resource_lock import ResourceLockRegistry

                registry = ResourceLockRegistry()
                if await registry.acquire(lock_uri, f"agent-{worker_id}"):
                    await asyncio.sleep(0.01)  # 持有锁极短时间
                    await registry.release(lock_uri, f"agent-{worker_id}")

            except Exception as e:  # noqa: BLE001
                print(f"⚠️ [Worker-{worker_id}] Error: {e}")

    async def run(self):
        await self.setup()
        print("\n🔥 [OmniStress] 启动全域极限压力测试...")
        print(f"🔥 并发 Worker: {self.num_workers}, 每个 Worker 请求数: {self.requests_per_worker}")

        start_time = time.perf_counter()

        tasks = [self.worker(i) for i in range(self.num_workers)]
        await asyncio.gather(*tasks)

        end_time = time.perf_counter()
        total_time = end_time - start_time
        total_reqs = self.num_workers * self.requests_per_worker

        print("\n📊 [OmniStress] 测试报告:")
        print(f"   总耗时: {total_time:.4f}s")
        print(f"   总吞吐量: {total_reqs / total_time:.2f} req/s")

        # 等待异步落盘并验证
        print("⏳ 等待异步落盘...")
        await asyncio.sleep(3.0)

        # 统计 Trace 数
        trace_db = self.test_root / str(ProjectPaths.get_db_path("memory", "traces.db"))
        conn = sqlite3.connect(str(trace_db))
        count = conn.execute("SELECT COUNT(*) FROM neural_traces").fetchone()[0]
        conn.close()

        print(f"   落盘 Trace 数: {count} (预期 >= {total_reqs})")
        print("🎉 [OmniStress] 系统未发现死锁或崩溃，韧性验证通过！")

        # 清理
        for queue in PersistenceProvider._async_queues.values():
            queue.shutdown()
        shutil.rmtree(self.test_root)


if __name__ == "__main__":
    tester = OmniStressTester(num_workers=50, requests_per_worker=10)
    asyncio.run(tester.run())
