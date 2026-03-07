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
# Test Traceability ≡ Test
# 内涵 ≝ {Test, Traceability}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTraceability)}
# 功能 ⊢ {Test_Traceability, Init_Test, Validate_Traceability}
# =============================================================================

# test_traceability.py
import os
import sys
import unittest
from pathlib import Path

import pytest

# Set BOS_ROOT before importing any modules that use it
ROOT = Path(__file__).parent.parent.parent  # From tests/unit/ -> tests/ -> project root
os.environ["BOS_ROOT"] = str(ROOT)

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from nucleus.interfaces.bos_uri import BOSUri
from nucleus.Z_Microkernel.engine.trace_provider import Tracer

try:
    from organs.D_Execution.organs.execution_coordinator import Coordinator
except (ImportError, AttributeError):
    try:
        from organs.D_Execution.organs.coordinator import Coordinator
    except ImportError:
        pytest.skip("Cannot load execution coordinator")

class TestNeuralTraceability(unittest.IsolatedAsyncioTestCase):
    """全链路神经追踪测试"""

    async def asyncSetUp(self):
        self.db_path = ROOT / "organs" / "D-Memory" / "data" / "traces_test.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if self.db_path.exists():
            self.db_path.unlink()

        Tracer.mode = "sqlite"
        Tracer.db_path = str(self.db_path.absolute())
        Tracer._init_db()

    async def test_trace_propagation(self):
        # 1. 模拟根请求
        root_uri = BOSUri.parse("bos://execution/status")
        trace_id = root_uri.trace_id
        root_span = root_uri.span_id

        # 2. 执行调用，触发 Tracer
        res1 = await Coordinator.call(str(root_uri))
        print(f"DEBUG: Call 1 Result: {res1}")

        # 3. 模拟子请求
        child_uri = root_uri.spawn_child("economy", "ledger", "consume")
        self.assertEqual(child_uri.trace_id, trace_id)
        self.assertNotEqual(child_uri.span_id, root_span)

        # 注入 parent_span_id
        params = {"amount": 0.5, "reason": "test_trace", "_parent_span_id": root_span}
        res2 = await Coordinator.call(str(child_uri), params)
        print(f"DEBUG: Call 2 Result: {res2}")

        # 强制刷入异步数据库队列
        print(f"DEBUG: Flushing DB Queue at {Tracer.db_path}")
        from nucleus.Z_Microkernel.engine.persistence_provider import PersistenceProvider
        queue = PersistenceProvider.get_async_queue(Tracer.db_path)
        queue.shutdown()

        # 验证数据库文件大小
        if os.path.exists(Tracer.db_path):
            print(f"DEBUG: DB File Size: {os.path.getsize(Tracer.db_path)} bytes")
        else:
            print("DEBUG: DB File does not exist!")

        # 4. 验证数据库中是否落盘
        import sqlite3

        conn = sqlite3.connect(Tracer.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM neural_traces ORDER BY timestamp ASC").fetchall()
        conn.close()

        self.assertGreaterEqual(len(rows), 2)

        # 提取 root span 和 child span
        root_spans = [dict(r) for r in rows if r["span_id"] == root_span]
        child_spans = [dict(r) for r in rows if r["span_id"] == child_uri.span_id]

        self.assertEqual(len(root_spans), 1)
        self.assertEqual(len(child_spans), 1)

        row_root = root_spans[0]
        row_child = child_spans[0]

        self.assertEqual(row_root["trace_id"], trace_id)
        self.assertIsNone(row_root["parent_span_id"])

        self.assertEqual(row_child["trace_id"], trace_id)
        self.assertEqual(row_child["parent_span_id"], root_span)

        print(f"✅ 全链路追踪验证成功！TraceID: {trace_id}")
        print(f"   Root Span: {row_root['uri']} -> {row_root['status']}")
        print(f"   Child Span: {row_child['uri']} -> {row_child['status']}")


if __name__ == "__main__":
    unittest.main()
