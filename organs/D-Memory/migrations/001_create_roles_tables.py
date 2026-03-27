from __future__ import annotations

import logging
import os
import sqlite3
import sys

_log = logging.getLogger(__name__)


"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Memory/migrations/001_create_roles_tables.py'
Tags:
- auto-metadata
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory_Organ ≡ Memory_System
# 内涵 ≝ {Store, Retrieve, Index, Compact}
# 外延 ≝ {m | m ∈ D-Memory ∧ persists(m, Knowledge)}
# 功能 ⊢ {StoreMemories, RetrieveMemories, MaintainIndex}
# =============================================================================


def migrate(db_path: str) -> None:
    """
    Apply the roles schema to the database.
    """
    _log.info("Migrating database at %s...", db_path)

    # Read schema file
    from pathlib import Path
    schema_path = Path(__file__).resolve().parent.parent / "data" / "schema" / "roles_schema.sql"
    with open(schema_path) as f:
        schema_sql = f.read()

    # Connect to DB and execute schema
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.executescript(schema_sql)
        conn.commit()
        _log.info("Migration successful.")
    except Exception as e:
        conn.rollback()
        _log.error("Migration failed: %s", e)
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        _log.info("Usage: python 001_create_roles_tables.py <db_path>")
        sys.exit(1)

    migrate(sys.argv[1])
