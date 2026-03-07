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
# Parallel_Test ≡ Concurrency_Validation
# 内涵 ≝ {Parallel_Dispatch, Latency_Reduction, Agent_Send_Integrity}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, ArterialOrchestrator.Parallelism)}
# 功能 ⊢ {ValidateParallelDispatchExecution}
# =============================================================================

import os
import sqlite3
import sys
import time
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from agent_orchestrator import ArterialOrchestrator


class TestParallelOrchestration(unittest.TestCase):
    def setUp(self):
        self.db_path = "/tmp/test_parallel_tasks.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

        self.orchestrator = ArterialOrchestrator()
        self.orchestrator.db_path = self.db_path
        self.orchestrator._ensure_schema()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    @patch("agent_orchestrator.ArterialOrchestrator._resolve_target")
    @patch("bos_agent_router_bridge.agent_send_envelope", create=True)
    def test_dispatch_tasks_parallel(self, mock_agent_send, mock_resolve_target):
        """测试任务的并行分发"""
        from threading import Lock

        call_count = [0]
        count_lock = Lock()

        vision_id = "VIS-TEST"
        # 创建 5 个独立任务
        tasks = []
        for i in range(5):
            tid = f"TASK-{i}"
            tasks.append(tid)
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO tasks (id, parent_id, summary, capability_req, status) VALUES (?,?,?,?,?)",
                    (tid, vision_id, f"Summary {i}", "test.cap", "PENDING"),
                )

        mock_resolve_target.return_value = "worker-1"

        # 模拟 agent_send 耗时（例如网络 IO）
        def slow_send(*args, **kwargs):
            time.sleep(0.5)
            with count_lock:
                call_count[0] += 1
            return str(uuid.uuid4())

        mock_agent_send.side_effect = slow_send

        start_time = time.time()
        # 调用分发逻辑（dispatch_tasks 是协程，需要 asyncio.run）
        import asyncio

        asyncio.run(self.orchestrator.dispatch_tasks(vision_id))
        end_time = time.time()

        duration = end_time - start_time
        print(f"⏱️ Dispatch duration: {duration:.2f}s")

        # 如果是串行，耗时应 > 2.5s (5 * 0.5)
        # 如果是并行，耗时应显著小于 2.5s (理论上接近 0.5s + 开销)
        self.assertLess(duration, 2.0, "Tasks should be dispatched in parallel")
        self.assertEqual(call_count[0], 5)

    def test_validate_internal_state(self):
        """测试自检逻辑"""
        self.assertTrue(self.orchestrator.validate_internal_state())

    def test_resolve_target_no_registry(self):
        """测试没有注册表时的解析"""
        self.orchestrator._registry = None
        target = self.orchestrator._resolve_target("task-1", "cap")
        self.assertIsNone(target)


if __name__ == "__main__":
    unittest.main()
