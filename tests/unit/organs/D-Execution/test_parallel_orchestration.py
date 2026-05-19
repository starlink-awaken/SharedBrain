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
# Parallel_Test ≡ Concurrency_Validation
# 内涵 ≝ {Parallel_Dispatch, Latency_Reduction, Agent_Send_Integrity}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, ArterialOrchestrator.Parallelism)}
# 功能 ⊢ {ValidateParallelDispatchExecution}
# =============================================================================
import os
import sqlite3
import tempfile
import time
import unittest
import uuid
from unittest.mock import patch

from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.engine.task_store import TaskRecord
from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher


class TestParallelOrchestration(unittest.TestCase):
    def setUp(self):
        self.test_db = tempfile.mktemp(suffix=".db")
        self.orchestrator = ArterialOrchestrator()
        self.orchestrator.db_path = self.test_db
        self.orchestrator._ensure_schema()

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    @patch.object(WorkerDispatcher, "resolve_target")
    @patch.object(bos_agent_router_bridge, "agent_send_envelope")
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
            self.orchestrator._store.save(
                TaskRecord(
                    task_id=tid,
                    intent=f"Summary {i}",
                    parent_id=vision_id,
                    role_id="test.cap",
                )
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

    def test_ensure_schema_rebinds_store_to_updated_db_path(self):
        """测试切换 db_path 后 _ensure_schema 会重绑 TaskStore"""
        record = TaskRecord(
            task_id="TASK-REBIND",
            intent="verify store rebinding",
            parent_id="VIS-REBIND",
            role_id="test.cap",
        )

        self.orchestrator._store.save(record)

        with sqlite3.connect(self.test_db) as conn:
            row = conn.execute(
                "SELECT task_id FROM task_records WHERE task_id = ?",
                (record.task_id,),
            ).fetchone()

        self.assertIsNotNone(row)
        self.assertEqual(row[0], record.task_id)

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
