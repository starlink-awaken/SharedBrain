import pytest
import sqlite3
import os
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.engine.task_store import TaskStore, TaskState

def test_orchestrator_submits_to_task_records(tmp_path):
    """验证 Orchestrator 提交愿景时使用 TaskStore 写入正确的数据表。"""
    db_path = tmp_path / "aligned_tasks.db"
    orchestrator = ArterialOrchestrator(db_path=db_path)
    
    # 提交一个愿景
    intent = "Build a spaceship"
    vision_id = orchestrator.receive_vision(intent)
    
    # 验证数据是否进入了新表 task_records
    store = TaskStore(db_path=db_path)
    record = store.get(vision_id)
    
    assert record is not None
    assert record.intent == intent
    assert record.task_type == "vision"
    
    # 验证旧表 visions 是否为空或未写入（如果我们要彻底 Hard Cutover）
    conn = sqlite3.connect(db_path)
    # 即使表存在，也不应该有这条记录
    try:
        row = conn.execute("SELECT * FROM visions WHERE id = ?", (vision_id,)).fetchone()
        assert row is None
    except sqlite3.OperationalError:
        pass # 表不存在也符合预期
    conn.close()
