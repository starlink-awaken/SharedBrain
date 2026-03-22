"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: tests/unit
Summary: D-Memory URI registrar regression tests.
Authority: organs/D-Memory/AGENTS.md
---
"""

from __future__ import annotations

from organs.D_Memory.organs.uri_registrar import register_memory_routes


class _FakeRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


def test_register_memory_routes_attaches_expected_handlers() -> None:
    router = _FakeRouter()

    register_memory_routes(router)

    assert "memory" in router.routes
    for resource in ("gateway", "workspace", "fact", "write", "query", "forget", "resolve"):
        assert resource in router.routes["memory"]
        assert callable(router.routes["memory"][resource])
