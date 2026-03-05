import pytest
import json
from fastapi.testclient import TestClient
from bin.bos_daemon.main import app

client = TestClient(app)

def test_daemon_create_session():
    soul_data = {
        "identity": {"name": "DaemonTester", "role_id": "role_daemon_test_001"},
        "capabilities": ["test_capability"]
    }
    response = client.post("/bos/session/create", json={"soul_data": soul_data})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "session_id" in data
    
    # Verify the session actually exists in the manager (indirectly)
    session_id = data["session_id"]
    # We could add an endpoint to get session info to verify further
