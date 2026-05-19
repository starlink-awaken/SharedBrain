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
# Test Task Store Alignment ≡ Test
# 内涵 ≝ {Test, Task, Store, Alignment}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskStoreAlignment)}
# 功能 ⊢ {Test_Task, Task_Store, Store_Init}
# =============================================================================

import sqlite3

from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskStore


def test_task_record_schema_parity():
    """验证 TaskRecord 是否具备与遗留表对齐的字段。"""
    # 预期失败：目前没有 parent_id 字段
    record = TaskRecord(
        task_id="test-001",
        intent="root vision",
        parent_id="parent-001",  # 这行应该会报错
    )
    assert record.parent_id == "parent-001"


def test_task_store_migration_logic(tmp_path):
    """验证 TaskStore 启动时是否自动增补 parent_id 字段。"""
    db_path = tmp_path / "test_tasks.db"

    # 第一次初始化
    TaskStore(db_path=db_path)

    # 检查数据库表结构
    conn = sqlite3.connect(db_path)
    cur = conn.execute("PRAGMA table_info(task_records)")
    columns = [row[1] for row in cur.fetchall()]
    conn.close()

    # 预期失败：目前逻辑中没有 parent_id
    assert "parent_id" in columns
