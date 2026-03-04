# test_traceability.py
import unittest
import os
import shutil
from pathlib import Path
from nucleus.interfaces.bos_uri import BOSUri
from nucleus.Z_Microkernel.engine.trace_provider import Tracer
from organs.D_Execution.organs.execution_coordinator import Coordinator

class TestNeuralTraceability(unittest.TestCase):
    """全链路神经追踪测试"""

    def setUp(self):
        self.db_path = Path("organs/D-Memory/data/traces.db")
        if self.db_path.exists():
            os.remove(self.db_path)
            
        Tracer.mode = "sqlite"
        Tracer.db_path = str(self.db_path.absolute())
        Tracer._init_db()

    def test_trace_propagation(self):
        # 1. 模拟根请求
        root_uri = BOSUri.parse("bos://execution/status")
        trace_id = root_uri.trace_id
        root_span = root_uri.span_id
        
        # 2. 执行调用，触发 Tracer
        res1 = Coordinator.call(str(root_uri))
        
        # 3. 模拟子请求（比如由执行器发起的经济系统查询）
        child_uri = root_uri.spawn_child("economy", "ledger", "consume")
        self.assertEqual(child_uri.trace_id, trace_id)
        self.assertNotEqual(child_uri.span_id, root_span)
        
        # 注入 parent_span_id
        params = {"amount": 0.5, "reason": "test_trace", "_parent_span_id": root_span}
        res2 = Coordinator.call(str(child_uri), params)
        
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
