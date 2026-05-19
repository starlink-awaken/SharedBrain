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


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Daemon Session ≡ Test
# 内涵 ≝ {Test, Daemon, Session}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDaemonSession)}
# 功能 ⊢ {Test_Daemon, Daemon_Session, Session_Init}
# =============================================================================
from fastapi.testclient import TestClient

from bin.bos_daemon.main import app

client = TestClient(app)


def test_daemon_create_session():
    soul_data = {
        "identity": {"name": "DaemonTester", "role_id": "role_daemon_test_001"},
        "capabilities": ["test_capability"],
    }
    response = client.post("/bos/session/create", json={"soul_data": soul_data})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "session_id" in data

    # Verify the session actually exists in the manager (indirectly)
    data["session_id"]
    # We could add an endpoint to get session info to verify further
