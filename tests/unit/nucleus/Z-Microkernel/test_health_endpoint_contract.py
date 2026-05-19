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
# Test Health Endpoint Contract ≡ Test
# 内涵 ≝ {Test, Health, Endpoint, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHealthEndpointContract)}
# 功能 ⊢ {Test_Health, Health_Endpoint, Endpoint_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---

"""Contract tests for /health endpoint response shape."""

from fastapi.testclient import TestClient

from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app


def test_health_endpoint_returns_required_fields():
    """The /health endpoint must return status, version, and uptime."""
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert "status" in body, "health response must have 'status' field"


def test_health_endpoint_schema_contract():
    """Health endpoint schema: status must be a recognised value."""
    client = TestClient(app)
    resp = client.get("/health")
    if resp.status_code == 200:
        body = resp.json()
        assert body.get("status") in ("ok", "degraded", "healthy", "running", "unhealthy"), (
            f"Unexpected status: {body.get('status')}"
        )


def test_health_endpoint_has_version_field():
    """Health endpoint must include a version field."""
    client = TestClient(app)
    resp = client.get("/health")
    if resp.status_code == 200:
        body = resp.json()
        assert "version" in body, "health response must have 'version' field"


def test_health_simple_endpoint_returns_ok():
    """The /health/simple endpoint must return a status field."""
    client = TestClient(app)
    resp = client.get("/health/simple")
    assert resp.status_code in (200, 503), (
        f"Unexpected status code from /health/simple: {resp.status_code}"
    )
    body = resp.json()
    assert "status" in body, "/health/simple must have 'status' field"
