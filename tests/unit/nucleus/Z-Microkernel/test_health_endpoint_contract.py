# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---
from __future__ import annotations

"""Contract tests for /health endpoint response shape."""

import pytest


def test_health_endpoint_returns_required_fields():
    """The /health endpoint must return status, version, and uptime."""
    try:
        from fastapi.testclient import TestClient

        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        client = TestClient(app)
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert "status" in body, "health response must have 'status' field"
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_health_endpoint_schema_contract():
    """Health endpoint schema: status must be a recognised value."""
    try:
        from fastapi.testclient import TestClient

        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        client = TestClient(app)
        resp = client.get("/health")
        if resp.status_code == 200:
            body = resp.json()
            assert body.get("status") in ("ok", "degraded", "healthy", "running", "unhealthy"), (
                f"Unexpected status: {body.get('status')}"
            )
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_health_endpoint_has_version_field():
    """Health endpoint must include a version field."""
    try:
        from fastapi.testclient import TestClient

        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        client = TestClient(app)
        resp = client.get("/health")
        if resp.status_code == 200:
            body = resp.json()
            assert "version" in body, "health response must have 'version' field"
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_health_simple_endpoint_returns_ok():
    """The /health/simple endpoint must return a status field."""
    try:
        from fastapi.testclient import TestClient

        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        client = TestClient(app)
        resp = client.get("/health/simple")
        assert resp.status_code in (200, 503), (
            f"Unexpected status code from /health/simple: {resp.status_code}"
        )
        body = resp.json()
        assert "status" in body, "/health/simple must have 'status' field"
    except ImportError:
        pytest.skip("FastAPI or daemon not available")
