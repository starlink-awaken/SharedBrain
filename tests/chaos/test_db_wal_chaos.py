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
# Test Db Wal Chaos ≡ Test
# 内涵 ≝ {Test, Db, Wal, Chaos}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDbWalChaos)}
# 功能 ⊢ {Test_Db, Db_Wal, Wal_Init}
# =============================================================================
# test_db_wal_chaos.py
import os
import threading
import time
import unittest

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider


class TestDBWALChaos(unittest.TestCase):
    """混沌测试：验证 SQLite WAL 模式下的并发写入稳定性"""

    TEST_DB = "organs/D-Immunity/data/chaos_test.db"

    def setUp(self):
        root = os.environ.get("BOS_ROOT", ".")
        self.db_path = os.path.join(root, self.TEST_DB)
        
        # Ensure parent directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

        # 初始化架构
        schema = """
        CREATE TABLE IF NOT EXISTS chaos_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thread_id TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """
        PersistenceProvider.initialize_db(self.db_path, schema)

    def tearDown(self):
        # 清理测试数据库及其 WAL 文件
        for f in [self.db_path, self.db_path + "-wal", self.db_path + "-shm"]:
            if os.path.exists(f):
                try:
                    os.remove(f)
                except OSError:
                    pass

    def _worker(self, thread_id, count, results):
        """并发写入 worker"""
        try:
            conn = PersistenceProvider.get_connection(self.db_path)
            with conn:
                for _ in range(count):
                    conn.execute("INSERT INTO chaos_events (thread_id) VALUES (?)", (thread_id,))
                    # 模拟轻微延迟
                    time.sleep(0.01)
            conn.close()
            results.append(True)
        except Exception as e:  # noqa: BLE001
            print(f"❌ Thread {thread_id} failed: {e}")
            results.append(False)

    def test_concurrent_writes(self):
        """测试 10 个线程并发写入 50 次，验证无锁死 (Database is locked)"""
        thread_count = 10
        writes_per_thread = 50
        threads = []
        results = []

        start_time = time.time()
        for i in range(thread_count):
            t = threading.Thread(target=self._worker, args=(f"T-{i}", writes_per_thread, results))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        duration = time.time() - start_time

        # 验证所有线程成功
        self.assertEqual(len(results), thread_count)
        self.assertTrue(all(results), "部分线程写入失败（可能发生了锁死）")

        # 验证记录总数
        conn = PersistenceProvider.get_connection(self.db_path)
        count = conn.execute("SELECT COUNT(*) FROM chaos_events").fetchone()[0]
        conn.close()

        expected = thread_count * writes_per_thread
        print(f"✅ 并发测试通过: 成功写入 {count}/{expected} 条记录，耗时 {duration:.2f}s")
        self.assertEqual(count, expected)


if __name__ == "__main__":
    unittest.main()
