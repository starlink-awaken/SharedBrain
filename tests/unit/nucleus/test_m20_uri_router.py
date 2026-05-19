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
# Test M20 Uri Router ≡ Test
# 内涵 ≝ {Test, M20, Uri, Router}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM20UriRouter)}
# 功能 ⊢ {Test_M20, M20_Uri, Uri_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

"""
Targeted unit tests for nucleus/Z-Microkernel/gateways/uri_router.py

Covers:
- Valid bos://domain/resource parsing and dispatch
- Invalid URI formats (no scheme, too few path parts)
- Domain routing to registered handlers
- Error handling for unknown domains/resources
- register() / unregister() lifecycle
- list_routes() introspection
- call() convenience wrapper
- get_metrics() counters
- LRU cache hit/miss tracking
- Metrics after cache hits
"""

import unittest
from pathlib import Path

from nucleus.Z_Microkernel.gateways.uri_router import URIRouter, get_uri_router

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class TestURIRouterInit(unittest.TestCase):
    """Verify router comes up with expected default domains."""

    def setUp(self) -> None:
        self.router = URIRouter()

    def test_default_domains_present(self) -> None:
        routes = self.router.list_routes()
        for domain in ("agent", "tool", "execution", "microkernel", "core"):
            self.assertIn(domain, routes)

    def test_status_active_after_init(self) -> None:
        self.assertEqual(self.router.status, "ACTIVE")

    def test_get_uri_router_factory(self) -> None:
        r = get_uri_router()
        self.assertIsInstance(r, URIRouter)

    def test_source_uses_package_imports_without_path_mutation(self) -> None:
        source = (PROJECT_ROOT / "nucleus/Z-Microkernel/gateways/uri_router.py").read_text(
            encoding="utf-8"
        )

        self.assertNotIn("sys.path.insert", source)
        self.assertNotIn("nucleus/Z-Microkernel/core", source)
        self.assertNotIn("from metrics import", source)


class TestURIRouterRegisterResolve(unittest.TestCase):
    """Register a handler and resolve it via URI."""

    def setUp(self) -> None:
        self.router = URIRouter()
        self.called_with: list = []

    def _make_handler(self, name: str):
        def handler(params=None):
            self.called_with.append(name)
            return f"result-{name}"

        return handler

    def test_register_and_resolve_returns_callable(self) -> None:
        handler = self._make_handler("ping")
        self.router.register("agent", "test-ping", handler)
        resolved = self.router.resolve("bos://agent/test-ping")
        self.assertIs(resolved, handler)

    def test_resolve_calls_correct_domain(self) -> None:
        h_tool = self._make_handler("tool-action")
        h_agent = self._make_handler("agent-action")
        self.router.register("tool", "my-tool", h_tool)
        self.router.register("agent", "my-agent", h_agent)
        self.assertIs(self.router.resolve("bos://tool/my-tool"), h_tool)
        self.assertIs(self.router.resolve("bos://agent/my-agent"), h_agent)

    def test_register_increments_register_counter(self) -> None:
        before = self.router._register_total
        self.router.register("core", "widget", self._make_handler("w"))
        self.assertEqual(self.router._register_total, before + 1)

    def test_register_updates_active_routes_count(self) -> None:
        before = self.router._active_routes
        self.router.register("tool", "new-tool", self._make_handler("nt"))
        self.assertGreater(self.router._active_routes, before)


class TestURIRouterInvalidURIs(unittest.TestCase):
    """Reject malformed URIs with ValueError."""

    def setUp(self) -> None:
        self.router = URIRouter()

    def test_missing_scheme_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.router.resolve("agent/resource/action")

    def test_http_scheme_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.router.resolve("http://agent/resource")

    def test_only_scheme_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.router.resolve("bos://agent")

    def test_empty_string_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.router.resolve("")

    def test_unknown_resource_raises_key_error(self) -> None:
        with self.assertRaises(KeyError):
            self.router.resolve("bos://agent/nonexistent-resource")

    def test_error_increments_resolve_error_counter(self) -> None:
        before = self.router._resolve_error
        try:
            self.router.resolve("bad-uri-no-scheme")
        except ValueError:
            pass
        self.assertGreater(self.router._resolve_error, before)


class TestURIRouterUnregister(unittest.TestCase):
    """Unregister removes routes and returns correct boolean."""

    def setUp(self) -> None:
        self.router = URIRouter()
        self.router.register("tool", "removable", lambda: "x")

    def test_unregister_existing_returns_true(self) -> None:
        result = self.router.unregister("tool", "removable")
        self.assertTrue(result)

    def test_unregister_nonexistent_resource_returns_false(self) -> None:
        result = self.router.unregister("tool", "does-not-exist")
        self.assertFalse(result)

    def test_unregister_nonexistent_domain_returns_false(self) -> None:
        result = self.router.unregister("phantom-domain", "anything")
        self.assertFalse(result)

    def test_after_unregister_resolve_raises(self) -> None:
        self.router.unregister("tool", "removable")
        with self.assertRaises(KeyError):
            self.router.resolve("bos://tool/removable")

    def test_unregister_increments_counter(self) -> None:
        before = self.router._unregister_total
        self.router.unregister("tool", "removable")
        self.assertEqual(self.router._unregister_total, before + 1)


class TestURIRouterCallWrapper(unittest.TestCase):
    """call() convenience method dispatches and returns results."""

    def setUp(self) -> None:
        self.router = URIRouter()
        self.router.register("execution", "runner", lambda params=None: {"ok": True})

    def test_call_valid_uri_returns_result(self) -> None:
        result = self.router.call("bos://execution/runner")
        self.assertEqual(result, {"ok": True})

    def test_call_invalid_uri_returns_error_dict(self) -> None:
        result = self.router.call("not-a-valid-uri")
        self.assertIsInstance(result, dict)
        self.assertEqual(result.get("status"), "error")
        self.assertIn("message", result)


class TestURIRouterMetrics(unittest.TestCase):
    """get_metrics() returns consistent counters."""

    def setUp(self) -> None:
        self.router = URIRouter()
        self.router.register("agent", "ping", lambda: "pong")

    def test_metrics_keys_present(self) -> None:
        m = self.router.get_metrics()
        self.assertIn("uri_router", m)
        ur = m["uri_router"]
        for key in (
            "resolve_total",
            "resolve_success",
            "resolve_error",
            "register_total",
            "active_routes",
            "cache",
        ):
            self.assertIn(key, ur)

    def test_metrics_cache_has_required_fields(self) -> None:
        m = self.router.get_metrics()
        cache = m["uri_router"]["cache"]
        for key in ("hits", "misses", "hit_rate", "size", "max_size"):
            self.assertIn(key, cache)

    def test_successful_resolve_increments_success(self) -> None:
        before = self.router._resolve_success
        self.router.resolve("bos://agent/ping")
        self.assertGreater(self.router._resolve_success, before)

    def test_cache_hit_after_second_resolve(self) -> None:
        self.router.resolve("bos://agent/ping")  # miss — populates cache
        hits_before = self.router._cache_hits
        self.router.resolve("bos://agent/ping")  # should hit cache
        self.assertGreater(self.router._cache_hits, hits_before)

    def test_shutdown_changes_status(self) -> None:
        self.router.shutdown()
        self.assertEqual(self.router.status, "SHUTDOWN")


if __name__ == "__main__":
    unittest.main()
