# ---
# domain: Z-Microkernel
# layer: nucleus
# status: active
# ---
from __future__ import annotations

"""Static contract tests for B-OS daemon API startup configuration.

These tests verify the application object is correctly configured without
needing to actually start the server process.
"""

import pytest


def test_app_has_routes_registered():
    """The FastAPI app must have at least one route registered."""
    try:
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        routes = [r for r in app.routes if hasattr(r, "path")]
        assert len(routes) >= 1, "Expected at least one route registered on the app"
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_app_has_title_configured():
    """The FastAPI app must have a non-empty title."""
    try:
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        assert app.title, "FastAPI app must have a title configured"
        assert len(app.title) > 0, "FastAPI app title must be non-empty"
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_app_exposes_health_route():
    """The /health route must be registered on the app."""
    try:
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        route_paths = [getattr(r, "path", "") for r in app.routes]
        assert "/health" in route_paths, (
            f"Expected /health route; found: {route_paths}"
        )
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_app_exposes_ready_route():
    """The /ready route must be registered for Kubernetes readiness probes."""
    try:
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        route_paths = [getattr(r, "path", "") for r in app.routes]
        assert "/ready" in route_paths, (
            f"Expected /ready route; found: {route_paths}"
        )
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_app_exposes_rpc_route():
    """The /bos/rpc route must be registered for CLI communication."""
    try:
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        route_paths = [getattr(r, "path", "") for r in app.routes]
        assert "/bos/rpc" in route_paths, (
            f"Expected /bos/rpc route; found: {route_paths}"
        )
    except ImportError:
        pytest.skip("FastAPI or daemon not available")


def test_app_title_contains_bos():
    """App title must reference B-OS or SharedBrain for identification."""
    try:
        from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app

        title_lower = app.title.lower()
        assert any(kw in title_lower for kw in ("bos", "sharedbrain", "b-os")), (
            f"App title '{app.title}' should reference B-OS or SharedBrain"
        )
    except ImportError:
        pytest.skip("FastAPI or daemon not available")
