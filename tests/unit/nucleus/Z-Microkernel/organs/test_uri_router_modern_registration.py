"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Modern import-path regression tests for URIRouter auto-registration.
Tags:
  - tests
  - uri-router
  - execution
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from nucleus.Z_Microkernel.organs.uri_router import URIRouter


def test_router_registers_execution_coordinator_via_package_imports() -> None:
    """execution/coordinator must remain registered under package imports."""
    router = URIRouter()
    routes = router.list_routes()

    assert "execution" in routes
    assert "coordinator" in routes["execution"]
