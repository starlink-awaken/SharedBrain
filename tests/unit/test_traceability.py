# test_traceability.py
import unittest
import os
import sys
import shutil
import importlib.util
from pathlib import Path

import pytest

# Set BOS_ROOT before importing any modules that use it
ROOT = Path(__file__).parent.parent.parent  # From tests/unit/ -> tests/ -> project root
os.environ["BOS_ROOT"] = str(ROOT)

# Setup paths and load modules directly

# Load bos_uri
bos_uri_path = ROOT / "nucleus/interfaces/bos_uri.py"
spec = importlib.util.spec_from_file_location("bos_uri", str(bos_uri_path))
bos_uri = importlib.util.module_from_spec(spec)
sys.modules["bos_uri"] = bos_uri
spec.loader.exec_module(bos_uri)
BOSUri = bos_uri.BOSUri

# Load trace_provider
trace_provider_path = ROOT / "nucleus/Z-Microkernel/engine/trace_provider.py"
spec = importlib.util.spec_from_file_location("trace_provider", str(trace_provider_path))
trace_provider = importlib.util.module_from_spec(spec)
sys.modules["trace_provider"] = trace_provider
spec.loader.exec_module(trace_provider)
Tracer = trace_provider.Tracer

# Load execution_coordinator
try:
    coordinator_path = ROOT / "organs/D-Execution/organs/execution_coordinator.py"
    spec = importlib.util.spec_from_file_location("execution_coordinator", str(coordinator_path))
    coordinator = importlib.util.module_from_spec(spec)
    sys.modules["execution_coordinator"] = coordinator
    spec.loader.exec_module(coordinator)
    Coordinator = coordinator.Coordinator
except (ImportError, AttributeError):
    try:
        coordinator_path = ROOT / "organs/D-Execution/organs/coordinator.py"
        spec = importlib.util.spec_from_file_location("coordinator", str(coordinator_path))
        coordinator = importlib.util.module_from_spec(spec)
        sys.modules["coordinator"] = coordinator
        spec.loader.exec_module(coordinator)
        Coordinator = coordinator.Coordinator
    except Exception:
        pytest.skip("Cannot load execution coordinator")

class TestNeuralTraceability(unittest.TestCase):
    """全链路神经追踪测试"""

    def setUp(self):
        self.db_path = ROOT / "organs" / "D-Memory" / "data" / "traces_test.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if self.db_path.exists():
            self.db_path.unlink()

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
