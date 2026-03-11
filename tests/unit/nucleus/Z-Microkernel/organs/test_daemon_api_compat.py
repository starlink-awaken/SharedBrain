"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

import os

from fastapi.testclient import TestClient

os.environ.setdefault("BOS_ROOT", "/tmp/sharedbrain-test")

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api


class _RouterStub:
    last_uri = None
    last_params = None

    @classmethod
    async def call(cls, uri: str, params: dict | None = None):
        cls.last_uri = uri
        cls.last_params = params
        return {"status": "success", "echo": {"uri": uri, "params": params or {}}}


def test_legacy_call_endpoint_accepts_payload(monkeypatch):
    monkeypatch.setattr(daemon_api, "_router_available", True)
    monkeypatch.setattr(daemon_api, "_Router", _RouterStub)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/call",
        json={"uri": "bos://execution/intent/digest", "payload": {"goal": "test compat"}},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert _RouterStub.last_uri == "bos://execution/intent/digest"
    assert _RouterStub.last_params == {"goal": "test compat"}


def test_bos_rpc_endpoint_still_accepts_params(monkeypatch):
    monkeypatch.setattr(daemon_api, "_router_available", True)
    monkeypatch.setattr(daemon_api, "_Router", _RouterStub)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={"uri": "bos://execution/status", "params": {"limit": 5}},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert _RouterStub.last_uri == "bos://execution/status"
    assert _RouterStub.last_params == {"limit": 5}
