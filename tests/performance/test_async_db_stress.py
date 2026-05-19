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
# Test Async Db Stress ≡ Test
# 内涵 ≝ {Test, Async, Db, Stress}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAsyncDbStress)}
# 功能 ⊢ {Test_Async, Async_Db, Db_Init}
# =============================================================================
# test_async_db_stress.py
import os
import shutil
import sqlite3
import threading
import time
import unittest
from pathlib import Path

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider
from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import TraceProvider
from nucleus.Z_Microkernel.organs.paths import ProjectPaths


class TestAsyncDBStress(unittest.TestCase):
    """压力测试：验证 AsyncDBQueue 在高并发写入下的性能与稳定性"""

    def setUp(self):
        self.test_root = Path("tmp_perf_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        self.db_path = self.test_root / str(ProjectPaths.get_db_path("memory", "traces.db"))
        self.tracer = TraceProvider(mode="sqlite")

    def tearDown(self):
        # 确保异步线程退出
        queue = PersistenceProvider.get_async_queue(str(self.db_path))
        queue.shutdown()

        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_high_concurrency_writes(self):
        print("\n🚀 [Stress] 启动高并发异步写入测试 (50 线程)...")
        num_threads = 50
        writes_per_thread = 20
        total_expected = num_threads * writes_per_thread

        def worker(tid):
            for i in range(writes_per_thread):
                self.tracer.record_span(
                    trace_id=f"trace-{tid}",
                    span_id=f"span-{tid}-{i}",
                    uri="bos://test/perf",
                    status="success",
                    duration_ms=1.5,
                    agent_id=f"worker-{tid}",
                )

        threads = []
        start_time = time.time()
        for i in range(num_threads):
            t = threading.Thread(target=worker, args=(i,))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        end_time = time.time()
        print(f"✅ [Stress] 并发请求发起完毕，耗时: {end_time - start_time:.4f}s")

        # 等待异步队列刷新
        print("⏳ [Stress] 等待异步刷新落盘...")
        time.sleep(3.0)

        # 验证落盘数据
        conn = sqlite3.connect(str(self.db_path))
        count = conn.execute("SELECT COUNT(*) FROM neural_traces").fetchone()[0]
        conn.close()

        print(f"📊 [Stress] 预期落盘: {total_expected}, 实际落盘: {count}")
        self.assertEqual(count, total_expected, "数据丢失或写入失败")
        print("🎉 [Stress] 高并发稳定性验证成功！无任何 Database Lock 报错。")


if __name__ == "__main__":
    unittest.main()
