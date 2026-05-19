from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: tests/unit/organs/D-Execution
Layer: L3
Summary: Regression tests for the CognitiveGateway SQLite bootstrap seam
---
"""

import sqlite3
from pathlib import Path

from organs.D_Execution.organs.engine.cognitive_gateway import _bootstrap_cognitive_schema


def test_bootstrap_cognitive_schema_creates_cognitive_pools_table(tmp_path: Path) -> None:
    db_path = tmp_path / "cognitive.db"
    conn = sqlite3.connect(str(db_path))
    try:
        _bootstrap_cognitive_schema(conn)
    finally:
        conn.close()

    verify_conn = sqlite3.connect(str(db_path))
    try:
        row = verify_conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'cognitive_pools'
            """
        ).fetchone()
    finally:
        verify_conn.close()

    assert row == ("cognitive_pools",)
