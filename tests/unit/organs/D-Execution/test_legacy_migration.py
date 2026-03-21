import pytest
import sqlite3
import os
import time
from organs.D_Execution.organs.engine.task_store import TaskStore, TaskRecord, TaskState

def test_legacy_data_migration(tmp_path):
    """验证从旧表 (visions/tasks) 到新表 (task_records) 的自动迁移。"""
    db_path = tmp_path / "legacy_tasks.db"
    conn = sqlite3.connect(db_path)
    
    # 1. 创建旧表结构并插入测试数据
    conn.execute("CREATE TABLE visions (id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)")
    conn.execute("CREATE TABLE tasks (id TEXT PRIMARY KEY, parent_id TEXT, summary TEXT, status TEXT, created_at REAL, updated_at REAL)")
    
    now = time.time()
    conn.execute("INSERT INTO visions VALUES (?, ?, ?, ?)", ("VIS-OLD-1", "Legacy Vision", "DECOMPOSED", now))
    conn.execute("INSERT INTO tasks (id, parent_id, summary, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)", 
                 ("TASK-OLD-1", "VIS-OLD-1", "Legacy Task", "PENDING", now, now))
    conn.commit()
    conn.close()
    
    # 2. 初始化 TaskStore (它应该自动执行迁移逻辑)
    # 预期失败：目前 TaskStore 还不具备从其它表“偷数据”的功能
    store = TaskStore(db_path=db_path)
    
    # 3. 验证数据是否已在 task_records 中
    v_record = store.get("VIS-OLD-1")
    t_record = store.get("TASK-OLD-1")
    
    assert v_record is not None
    assert v_record.intent == "Legacy Vision"
    assert v_record.task_type == "vision"
    
    assert t_record is not None
    assert t_record.parent_id == "VIS-OLD-1"
    assert t_record.task_type == "task"
