from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/migrations/002_add_resilience_to_ledger.py'
Tags:
- auto-metadata
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""Module for updating the metabolic ledger schema with resilience columns."""
import logging
import sqlite3

_log = logging.getLogger(__name__)


def migrate():
    """Adds retry columns to the metabolic_particles table."""
    db_path = "organs/D-Execution/data/tasks.db"

    conn = sqlite3.connect(db_path)
    try:
        _log.info("Applying migration (resilience) to %s...", db_path)
        # SQLite ALTER TABLE doesn't support multiple columns in one statement easily
        # or IF NOT EXISTS for columns in older versions.
        # We'll try each one.
        columns = [
            ("retry_count", "INTEGER DEFAULT 0"),
            ("max_retries", "INTEGER DEFAULT 3"),
            ("failure_reason", "TEXT"),
        ]

        for col_name, col_type in columns:
            try:
                conn.execute(f"ALTER TABLE metabolic_particles ADD COLUMN {col_name} {col_type}")
                _log.info("  Added column: %s", col_name)
            except sqlite3.OperationalError as e:
                if "duplicate column name" in str(e):
                    _log.info("  Column already exists: %s", col_name)
                else:
                    raise

        conn.commit()
        _log.info("Migration successful.")
    except Exception as e:  # noqa: BLE001
        _log.error("Migration failed: %s", e)
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
