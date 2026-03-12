from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/migrations/003_rename_required_caps.py'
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

"""Module for renaming required_caps to required_capabilities in metabolic ledger."""
import logging
import sqlite3

_log = logging.getLogger(__name__)


def migrate():
    """Renames required_caps to required_capabilities."""
    db_path = "organs/D-Execution/data/tasks.db"

    conn = sqlite3.connect(db_path)
    try:
        _log.info("Renaming column in %s...", db_path)
        conn.execute(
            "ALTER TABLE metabolic_particles RENAME COLUMN required_caps TO required_capabilities"
        )
        conn.commit()
        _log.info("Migration successful.")
    except sqlite3.OperationalError as e:
        if "no such column" in str(e):
            _log.info("  Column already renamed or doesn't exist.")
        else:
            raise
    except Exception as e:  # noqa: BLE001
        _log.error("Migration failed: %s", e)
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
