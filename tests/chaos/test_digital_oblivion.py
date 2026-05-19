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
# Test Digital Oblivion ≡ Test
# 内涵 ≝ {Test, Digital, Oblivion}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDigitalOblivion)}
# 功能 ⊢ {Test_Digital, Digital_Oblivion, Oblivion_Init}
# =============================================================================
# test_digital_oblivion.py
import os
import shutil
import sqlite3
import time
import unittest
from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from organs.D_Excretion.organs.garbage_collector import GarbageCollector


class TestDigitalOblivion(unittest.TestCase):
    """测试数字遗忘与垃圾回收"""

    def setUp(self):
        self.test_root = Path("tmp_gc_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        # 1. 模拟 traces.db
        self.trace_db = self.test_root / str(ProjectPaths.get_db_path("memory", "traces.db"))
        self.trace_db.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.trace_db))
        conn.execute(
            "CREATE TABLE IF NOT EXISTS neural_traces (id INTEGER PRIMARY KEY, timestamp REAL, uri TEXT)"
        )
        # 插入两条过期数据
        conn.execute(
            "INSERT INTO neural_traces (timestamp, uri) VALUES (?, ?)",
            (time.time() - 1000, "bos://old/trace"),
        )
        conn.commit()
        conn.close()

        # 2. 模拟 .trash
        self.trash_dir = self.test_root / ".trash"
        self.trash_dir.mkdir()
        (self.trash_dir / "legacy_log.txt").write_text("Obsolete content")

        self.collector = GarbageCollector()

    def tearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    def test_gc_cycle(self):
        print("\n🧹 [Chaos] 启动垃圾回收测试...")

        # 执行 GC (保留 0 天)
        self.collector.run_gc_cycle(trace_retention_days=0)

        # 验证 1: Trace 是否清理
        conn = sqlite3.connect(str(self.trace_db))
        count = conn.execute("SELECT COUNT(*) FROM neural_traces").fetchone()[0]
        conn.close()
        self.assertEqual(count, 0)
        print("✅ 成功验证 Trace 物理抹除。")

        # 2: Trash 是否压缩并清理
        self.assertEqual(len(list(self.trash_dir.iterdir())), 0)
        archives = list((self.test_root / "data/db/organs/excretion/archives").iterdir())
        self.assertGreater(len(archives), 0)
        self.assertTrue(archives[0].name.endswith(".tar.gz"))
        print(f"✅ 成功验证 Trash 归档并清理: {archives[0].name}")


if __name__ == "__main__":
    unittest.main()
