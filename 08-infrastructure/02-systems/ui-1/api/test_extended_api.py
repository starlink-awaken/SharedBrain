import pytest
from fastapi.testclient import TestClient
import json
import sys
from pathlib import Path


api_dir = Path(__file__).parent
sys.path.insert(0, str(api_dir))

from main import app

client = TestClient(app)


def test_knowledge_endpoint_no_query():
    response = client.get("/api/knowledge")
    assert response.status_code == 400
    assert response.json() == {"detail": "Query parameter is required"}


def test_knowledge_endpoint_with_query():

    response = client.get("/api/knowledge?query=test")
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert data["query"] == "test"
    assert "results" in data
    assert isinstance(data["results"], list)


def test_chat_endpoint_streaming():

    payload = {"message": "hello"}


    with client.stream("POST", "/api/chat", json=payload) as response:
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/event-stream; charset=utf-8"


        lines = []
        for line in response.iter_lines():
            if line:
                lines.append(line)
            if len(lines) >= 3:
                break

        assert len(lines) > 0

        assert lines[0].startswith("data: ")
        try:
            data = json.loads(lines[0][6:])
            assert data["type"] == "start"
        except json.JSONDecodeError:
            pytest.fail("Failed to parse SSE JSON data")
