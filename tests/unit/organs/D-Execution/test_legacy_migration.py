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
# Test Legacy Migration ≡ Test
# 内涵 ≝ {Test, Legacy, Migration}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLegacyMigration)}
# 功能 ⊢ {Test_Legacy, Legacy_Migration, Migration_Init}
# =============================================================================

import sqlite3
import time

from organs.D_Execution.organs.engine.task_store import (
    LEGACY_TASK_STATUS_MAP,
    LEGACY_VISION_STATUS_MAP,
    TaskState,
    TaskStore,
)


def test_legacy_data_migration(tmp_path):
    """验证从旧表 (visions/tasks) 到新表 (task_records) 的自动迁移。"""
    db_path = tmp_path / "legacy_tasks.db"
    conn = sqlite3.connect(db_path)

    # 1. 创建旧表结构并插入测试数据
    conn.execute(
        "CREATE TABLE visions (id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)"
    )
    conn.execute(
        "CREATE TABLE tasks (id TEXT PRIMARY KEY, parent_id TEXT, summary TEXT, status TEXT, created_at REAL, updated_at REAL)"
    )

    now = time.time()
    conn.execute(
        "INSERT INTO visions VALUES (?, ?, ?, ?)", ("VIS-OLD-1", "Legacy Vision", "DECOMPOSED", now)
    )
    conn.execute(
        "INSERT INTO tasks (id, parent_id, summary, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        ("TASK-OLD-1", "VIS-OLD-1", "Legacy Task", "PENDING", now, now),
    )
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


def test_legacy_status_maps_remain_explicit() -> None:
    """Legacy status normalization stays locked for future slimming."""
    assert LEGACY_VISION_STATUS_MAP == {
        "PENDING": TaskState.pending,
        "ACTIVE": TaskState.running,
        "DECOMPOSED": TaskState.decomposed,
    }
    assert LEGACY_TASK_STATUS_MAP == {
        "PENDING": TaskState.pending,
        "ACTIVE": TaskState.running,
        "DISPATCHED": TaskState.running,
    }


def test_legacy_active_and_dispatched_rows_migrate_to_running(tmp_path):
    """ACTIVE / DISPATCHED legacy rows normalize into the running lifecycle state."""
    db_path = tmp_path / "legacy_running_tasks.db"
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE visions (id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)"
    )
    conn.execute(
        "CREATE TABLE tasks (id TEXT PRIMARY KEY, parent_id TEXT, summary TEXT, status TEXT, created_at REAL, updated_at REAL)"
    )

    now = time.time()
    conn.execute(
        "INSERT INTO visions VALUES (?, ?, ?, ?)", ("VIS-ACTIVE-1", "Legacy Vision", "ACTIVE", now)
    )
    conn.execute(
        "INSERT INTO tasks (id, parent_id, summary, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        ("TASK-DISPATCHED-1", "VIS-ACTIVE-1", "Legacy Task", "DISPATCHED", now, now),
    )
    conn.commit()
    conn.close()

    store = TaskStore(db_path=db_path)

    migrated_vision = store.get("VIS-ACTIVE-1")
    migrated_task = store.get("TASK-DISPATCHED-1")

    assert migrated_vision is not None
    assert migrated_vision.state is TaskState.running
    assert migrated_task is not None
    assert migrated_task.state is TaskState.running
