from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import os
import sqlite3

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Execution/rules/agent_lifecycle.md
Layer: L3
Constraint: "[!!] ARTERIAL_DB_INIT"
---
"""
# 🩸 大动脉任务数据库初始化 (Arterial Task DB)
# 职责: 为任务全生命周期提供物理存储，支持“愿景到反馈”的完整追溯。

_log = logging.getLogger(__name__)
DB_PATH = str(ProjectPaths.get_db_path("execution", "tasks.db"))


DB_PATH = str(ProjectPaths.get_db_path("execution", "tasks.db"))


def init_db() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. 愿景表 (Visions)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS visions (
            id TEXT PRIMARY KEY,
            content TEXT,
            status TEXT, -- PENDING, DECOMPOSED, COMPLETED
            created_at REAL
        )
    """
    )

    # 2. 任务表 (Tasks) - 支持多级父子关系
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY,
            parent_id TEXT, -- 指向 vision_id 或 parent_task_id
            summary TEXT,
            capability_req TEXT,
            assigned_worker TEXT,
            status TEXT, -- PENDING, RUNNING, SUCCESS, FAILED
            eu_cost REAL DEFAULT 0.0,
            feedback TEXT,
            created_at REAL,
            updated_at REAL
        )
    """
    )

    conn.commit()
    conn.close()
    _log.info("✅ [Arterial] 任务状态机数据库已就绪: {DB_PATH}")


if __name__ == "__main__":
    init_db()
