from __future__ import annotations

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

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
# Test Chaos E2e Trace Immune ≡ Test
# 内涵 ≝ {Test, Chaos, E2e, Trace, Immune}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestChaosE2eTraceImmune)}
# 功能 ⊢ {Test_Chaos, Chaos_E2e, E2e_Init}
# =============================================================================
# test_chaos_e2e_trace_immune.py
import os
import shutil
import sqlite3
import unittest
from pathlib import Path

from organs.D_Execution.organs.execution_coordinator import Coordinator
from organs.D_Immunity.organs.immunity_guard import ImmunityGuard


class TestChaosE2E(unittest.IsolatedAsyncioTestCase):
    """
    架构迭代综合演练 (E2E Chaos):
    场景: Agent 发起任务 -> 生成 Trace -> 触发安全违规 -> 激活自愈/冻结 -> 审计 Trace 链。
    """

    async def asyncSetUp(self):
        from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import (
            get_tracer,
            reset_tracer,
        )

        self.test_root = Path("tmp_chaos_e2e").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()

        # 建立目录结构
        Path(PathResolver.resolve_db("immunity", ".")).parent.mkdir(parents=True, exist_ok=True)
        Path(PathResolver.resolve_db("memory", ".")).parent.mkdir(parents=True, exist_ok=True)

        os.environ["BOS_ROOT"] = str(self.test_root)
        os.environ["BOS_AGENT_ID"] = "agent-chaos-test"

        # Reset tracer singleton so it picks up the new BOS_ROOT, then
        # override db_path to point at the test-local DB.
        reset_tracer()
        self.trace_db = self.test_root / "data/db/organs/memory/traces.db"
        self.trace_db.parent.mkdir(parents=True, exist_ok=True)
        tracer = get_tracer()
        tracer.db_path = str(self.trace_db)
        tracer._init_db()

        # 初始化 Immunity Guard
        self.audit_db = self.test_root / "data/db/organs/immunity/audit_log.db"
        self.audit_db.parent.mkdir(parents=True, exist_ok=True)
        self.guard = ImmunityGuard(db_path=str(self.audit_db))
        self.guard._freeze_threshold = 2  # 调低阈值以便测试

    async def asyncTearDown(self):
        from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import reset_tracer

        reset_tracer()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    @unittest.skipIf(os.name == "nt", "Audit hooks behavior varies on Windows")
    async def test_full_incident_lifecycle(self):
        from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import get_tracer

        print("\n🚀 [E2E Chaos] 启动架构迭代综合演练...")

        # 1. 发起初始调用 (产生根 Trace)
        root_uri = "bos://execution/status"
        await Coordinator.call(root_uri)

        # 强制刷入异步数据库队列
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        tracer = get_tracer()
        queue = PersistenceProvider.get_async_queue(tracer.db_path)
        queue.shutdown()

        # 2. 模拟连续的违规操作
        print("⚡ [E2E] 模拟连续越权行为记录...")
        for _i in range(3):
            self.guard.log_threat(
                "agent-chaos-test", "open", ("Z-Spore/dna/axiom.md", "w"), threat_level=3
            )

        # 3. 验证是否触发了冻结
        frozen_db = self.test_root / "data/db/organs/immunity/frozen_agents.db"
        self.assertTrue(frozen_db.exists(), "frozen_agents.db 应该已创建")

        conn = sqlite3.connect(str(frozen_db))
        row = conn.execute(
            "SELECT * FROM frozen_agents WHERE agent_id = 'agent-chaos-test'"
        ).fetchone()
        conn.close()
        self.assertIsNotNone(row, "Agent 应该已被冻结记录")
        print(f"❄️ [E2E] 验证成功: Agent 已被免疫系统自动冻结。原因: {row[2]}")

        # 4. 验证 Trace 链完整性
        # Re-init to ensure table exists after async queue flush
        tracer._init_db()
        conn = sqlite3.connect(str(self.trace_db))
        conn.row_factory = sqlite3.Row
        traces = conn.execute("SELECT * FROM neural_traces").fetchall()
        conn.close()

        self.assertGreaterEqual(len(traces), 1)
        print(f"🔍 [E2E] 捕获到 {len(traces)} 个神经跨度。")

        print("🎉 [E2E] 架构迭代综合场景验证圆满完成。")


if __name__ == "__main__":
    unittest.main()
