from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""


import os
import sqlite3

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dashboard Enhancement ≡ Test
# 内涵 ≝ {Test, Dashboard, Enhancement}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDashboardEnhancement)}
# 功能 ⊢ {Test_Dashboard, Dashboard_Enhancement, Enhancement_Init}
# =============================================================================
from contextlib import closing
from unittest.mock import patch

from nucleus.Z_Microkernel.organs.leviathan_dashboard import LeviathanDashboard
from nucleus.Z_Microkernel.organs.paths import ProjectPaths


def test_dashboard_render_contains_soul_and_symphony(tmp_path):
    # Setup mock DBs
    root = tmp_path
    os.environ["BOS_ROOT"] = str(root)

    session_db = root / str(ProjectPaths.get_core_db_path("sessions.db"))
    session_db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(session_db)) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS sessions (session_id TEXT, soul_data TEXT, created_at DATETIME, updated_at DATETIME)"
        )
        conn.execute(
            'INSERT OR IGNORE INTO sessions (session_id, soul_data) VALUES (\'sess_001\', \'{"identity": {"role_id": "Architect"}}\')'
        )
        conn.commit()

    # Mock rendering output
    dash = LeviathanDashboard(root_dir=str(root))

    with patch("nucleus.Z_Microkernel.organs.leviathan_dashboard._log.info") as mock_log:
        dash.render()

        # Join all call args
        output = "\n".join([args[0][0] for args in mock_log.call_args_list])

        # Verify new sections are present
        assert "[活跃灵魂 (Active Soul Sessions)]" in output
        assert "Architect" in output
        # Assuming we'll add Symphony section too
        assert "[交响乐进度 (Symphony Progress)]" in output
