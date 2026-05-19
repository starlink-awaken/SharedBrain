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
# Test Dead Letter Queue ≡ Test
# 内涵 ≝ {Test, Dead, Letter, Queue}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestDeadLetterQueue)}
# 功能 ⊢ {Test_Dead, Dead_Letter, Letter_Init}
# =============================================================================

import os
import sqlite3
import time

from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase


class MockAgent(AgentDaemonBase):
    def __init__(self, root):
        self.root = root
        self.agent_id = "Test-Worker"
        self.instance_id = "inst-1"
        self.current_eu = 1000.0
        self._mcp_receive_envelopes = None
        self._mcp_send_envelope = None
        self._mcp_ack = None
        self._interceptor = None
        self._workspace_manager = None

    def process_task(self, payload):
        return {"status": "ERROR"}

def test_task_moves_to_dead_letter_after_max_retries(tmp_path):
    root = str(tmp_path)
    # Set BOS_ROOT so PathResolver finds our temp dir
    os.environ["BOS_ROOT"] = root

    db_dir = os.path.join(root, "data/db/organs/execution")
    os.makedirs(db_dir, exist_ok=True)
    db_path = os.path.join(db_dir, "tasks.db")

    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE task_records (
            task_id TEXT PRIMARY KEY,
            intent TEXT,
            state TEXT,
            retry_count INTEGER DEFAULT 0,
            max_retries INTEGER DEFAULT 1,
            retry_delay REAL DEFAULT 1.0,
            backoff_factor REAL DEFAULT 2.0,
            next_retry_at REAL,
            updated_at REAL,
            worker_id TEXT,
            result TEXT,
            error TEXT,
            task_type TEXT,
            estimated_eu REAL,
            metadata TEXT DEFAULT '{}'
        )
    """)
    conn.execute("""
        CREATE TABLE task_results (
            task_id TEXT,
            worker_id TEXT,
            success INTEGER,
            output TEXT,
            eu_consumed REAL,
            duration_s REAL,
            quality_score REAL,
            error TEXT,
            created_at REAL
        )
    """)

    # Insert a task that has already reached max_retries (1/1)
    conn.execute(
        "INSERT INTO task_records (task_id, intent, state, retry_count, max_retries, task_type, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("T-FAIL", "Test", "running", 1, 1, "task", time.time())
    )
    conn.commit()
    conn.close()

    agent = MockAgent(root)
    # Mock result
    result = {"status": "ERROR", "error": "Persistent failure"}

    # Execution
    agent._report_experience("T-FAIL", result, 100.0)

    # Verification
    conn = sqlite3.connect(db_path)
    row = conn.execute("SELECT state, retry_count FROM task_records WHERE task_id='T-FAIL'").fetchone()
    # Cleanup env
    del os.environ["BOS_ROOT"]

    assert row[0] == "dead_letter"
    conn.close()
