import os
import sqlite3
from unittest.mock import patch
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

from nucleus.Z_Microkernel.organs.leviathan_dashboard import LeviathanDashboard


def test_dashboard_render_contains_soul_and_symphony(tmp_path):
    # Setup mock DBs
    root = tmp_path
    os.environ["BOS_ROOT"] = str(root)

    session_db = root / str(ProjectPaths.get_core_db_path("sessions.db"))
    session_db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(session_db) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS sessions (session_id TEXT, soul_data TEXT, created_at DATETIME, updated_at DATETIME)"
        )
        conn.execute(
            'INSERT OR IGNORE INTO sessions (session_id, soul_data) VALUES (\'sess_001\', \'{"identity": {"role_id": "Architect"}}\')'
        )


    # Mock rendering output
    dash = LeviathanDashboard(root_dir=str(root))

    with patch('nucleus.Z_Microkernel.organs.leviathan_dashboard._log.info') as mock_log:
        dash.render()

        # Join all call args
        output = "\n".join([args[0][0] for args in mock_log.call_args_list])

        # Verify new sections are present
        assert "[活跃灵魂 (Active Soul Sessions)]" in output
        assert "Architect" in output
        # Assuming we'll add Symphony section too
        assert "[交响乐进度 (Symphony Progress)]" in output
