# test_traceability.py
import os
import sqlite3
import sys
from pathlib import Path

import pytest

from nucleus.interfaces.bos_uri import BOSUri
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from organs.D_Execution.organs.execution_coordinator import Coordinator
except (ImportError, AttributeError):
    try:
        from organs.D_Execution.organs.coordinator import Coordinator
    except ImportError:
        pytest.skip("Cannot load execution coordinator")


@pytest.mark.asyncio
class TestNeuralTraceability:
    """全链路神经追踪测试"""

    async def test_trace_propagation(self, bos_sandbox):
        from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import Tracer

        # 使用沙盒路径
        db_path = ProjectPaths.get_db_path("memory", "traces_test.db")

        # 确保 Tracer 使用此路径
        Tracer.mode = "sqlite"
        Tracer.db_path = str(db_path.absolute())
        Tracer._init_db()

        # 1. 模拟根请求
        root_uri = BOSUri.parse("bos://execution/status")
        trace_id = root_uri.trace_id
        root_span = root_uri.span_id

        # 2. 执行调用，触发 Tracer
        res1 = await Coordinator.call(str(root_uri))

        # 3. 模拟子请求
        child_uri = root_uri.spawn_child("economy", "ledger", "consume")

        # 注入 parent_span_id
        params = {"amount": 0.5, "reason": "test_trace", "_parent_span_id": root_span}
        res2 = await Coordinator.call(str(child_uri), params)

        # 强制刷入异步数据库队列
        from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
            PersistenceProvider,
        )

        queue = PersistenceProvider.get_async_queue(Tracer.db_path)
        queue.shutdown()

        # 4. 验证数据库中是否落盘
        conn = sqlite3.connect(Tracer.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM neural_traces ORDER BY timestamp ASC").fetchall()
        conn.close()

        assert len(rows) >= 2

        # 提取 root span 和 child span
        root_spans = [dict(r) for r in rows if r["span_id"] == root_span]
        child_spans = [dict(r) for r in rows if r["span_id"] == child_uri.span_id]

        assert len(root_spans) == 1
        assert len(child_spans) == 1

        row_root = root_spans[0]
        row_child = child_spans[0]

        assert row_root["trace_id"] == trace_id
        assert row_root["parent_span_id"] is None

        assert row_child["trace_id"] == trace_id
        assert row_child["parent_span_id"] == root_span

        print(f"✅ 全链路追踪验证成功！TraceID: {trace_id}")
        print(f"   Root Span: {row_root['uri']} -> {row_root['status']}")
        print(f"   Child Span: {row_child['uri']} -> {row_child['status']}")
