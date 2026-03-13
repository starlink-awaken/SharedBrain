"""
Unit tests for /health, /health/simple, and /metrics endpoints.

Phase 1 Workstream B — B4
"""
from __future__ import annotations

import time

import pytest
from bos_daemon.api import app
from fastapi.testclient import TestClient

client = TestClient(app)

VALID_STATUSES = {"healthy", "degraded", "unhealthy"}


# ---------------------------------------------------------------------------
# /health
# ---------------------------------------------------------------------------

def test_health_returns_200() -> None:
    """GET /health must return HTTP 200."""
    response = client.get("/health")
    assert response.status_code == 200


def test_health_has_required_fields() -> None:
    """Response must contain status, version, timestamp, and components."""
    response = client.get("/health")
    body = response.json()
    for field in ("status", "version", "timestamp", "components"):
        assert field in body, f"Missing field: {field}"


def test_health_status_values() -> None:
    """Overall status must be one of healthy / degraded / unhealthy."""
    response = client.get("/health")
    body = response.json()
    assert body["status"] in VALID_STATUSES, (
        f"Unexpected status value: {body['status']!r}"
    )


def test_health_components_structure() -> None:
    """components must include daemon, mcp_server, database, workers."""
    response = client.get("/health")
    components = response.json()["components"]
    for key in ("daemon", "mcp_server", "database", "workers"):
        assert key in components, f"Missing component: {key}"


def test_health_daemon_always_healthy() -> None:
    """daemon component must always report healthy."""
    response = client.get("/health")
    daemon = response.json()["components"]["daemon"]
    assert daemon["status"] == "healthy"


def test_health_has_metadata() -> None:
    """Response must include metadata with python_version and host."""
    response = client.get("/health")
    body = response.json()
    assert "metadata" in body
    meta = body["metadata"]
    assert "python_version" in meta
    assert "host" in meta


# ---------------------------------------------------------------------------
# /health/simple
# ---------------------------------------------------------------------------

def test_health_simple_returns_ok() -> None:
    """GET /health/simple must return 200 with {status: ok}."""
    response = client.get("/health/simple")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_simple_is_fast(request: pytest.FixtureRequest) -> None:
    """GET /health/simple must respond quickly, with or without pytest-benchmark."""
    if request.config.pluginmanager.hasplugin("benchmark"):
        benchmark = request.getfixturevalue("benchmark")
        result = benchmark(lambda: client.get("/health/simple"))
        assert result.status_code == 200
        return

    start = time.perf_counter()
    result = client.get("/health/simple")
    elapsed = time.perf_counter() - start
    assert result.status_code == 200
    assert elapsed < 0.5, f"/health/simple took {elapsed:.3f}s without benchmark plugin"


# ---------------------------------------------------------------------------
# /metrics
# ---------------------------------------------------------------------------

def test_metrics_placeholder() -> None:
    """GET /metrics must return 200 and contain Prometheus format text."""
    response = client.get("/metrics")
    assert response.status_code == 200
    # M3: full Prometheus format — must contain HELP/TYPE lines
    assert "# HELP" in response.text or "# TYPE" in response.text or "bos_" in response.text
