from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/migrations/001_init_metabolic_ledger.py'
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

"""Module for initializing the metabolic ledger schema."""
import logging
import os
import sqlite3

_log = logging.getLogger(__name__)


def migrate() -> None:
    """Applies the metabolic ledger schema to the tasks database."""
    db_path = "data/db/organs/execution/tasks.db"
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    conn = sqlite3.connect(db_path)
    try:
        _log.info("Applying migration to %s...", db_path)
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS metabolic_particles (
                id TEXT PRIMARY KEY,
                parent_id TEXT,
                root_id TEXT,
                intent TEXT,
                stage TEXT,
                estimated_eu REAL,
                actual_eu REAL,
                expected_nectar REAL,
                required_caps TEXT,
                dependencies TEXT,
                assigned_role TEXT,
                payload TEXT,
                created_at REAL
            )
        """
        )
        conn.commit()
        _log.info("Migration successful.")
    except sqlite3.Error as e:
        _log.error("Migration failed: %s", e)
    finally:
        conn.close()


def main() -> None:
    """Main execution entry point."""
    migrate()


if __name__ == "__main__":
    main()
