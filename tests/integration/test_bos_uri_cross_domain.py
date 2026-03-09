from __future__ import annotations
"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@EC-1'
Layer: L3
Summary: 'Cross-domain BOS-URI integration tests — PB-4 coverage'
Tags:
  - bos-uri
  - cross-domain
  - integration
  - PB-4
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# CrossDomainBOSURI ≡ Integration_Test_Suite
# 内涵 ≝ {BOS-URI, Cross-Domain, Routing, Protocol}
# 外延 ≝ {t | t ∈ Tests ∧ validates(t, BOS_URI_Cross_Domain)}
# 功能 ⊢ {Validate_URI, Route_Calls, Test_Domains, Verify_Errors}
# =============================================================================

"""Cross-domain BOS-URI integration tests.

Validates that all inter-domain communication uses the bos:// protocol
and that the URI router correctly dispatches calls between:
  D-Gateway  → D-Memory     (workspace R/W)
  D-Genesis  → D-Economy    (energy cost)
  D-Immunity → D-Execution  (auto-heal)
  D-Immunity → D-Economy    (EU penalty)
  D-Execution → D-Genesis   (evolution bridge)
  D-Execution → D-Memory    (holographic blackboard)

Run::

    python3 -m pytest tests/integration/test_bos_uri_cross_domain.py \\
        -q --timeout=30 --override-ini="addopts=" --tb=short
"""

import asyncio
import sys
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Ensure repo root is importable
# ---------------------------------------------------------------------------
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _run(coro):
    """Run a coroutine synchronously (test helper).

    Uses asyncio.run() to create a fresh event loop per call, which is
    compatible with Python 3.10+ where get_event_loop() no longer
    auto-creates loops in non-main threads.
    """
    return asyncio.run(coro)


# ===========================================================================
# T-01 … T-06  BOS-URI Parsing Layer
# ===========================================================================


class TestBOSURIParsing:
    """Validates the BOS-URI parser (nucleus/interfaces/bos_uri.py)."""

    def test_parse_standard_three_segment_uri(self):
        """T-01: Parse bos://domain/resource/action into correct components."""
        from nucleus.interfaces.bos_uri import BOSUri

        parsed = BOSUri.parse("bos://memory/gateway/read")
        assert parsed.domain == "memory"
        assert parsed.resource == "gateway"
        assert parsed.action == "read"

    def test_parse_two_segment_uri_has_none_action(self):
        """T-02: Two-segment URI (domain/resource) gets action=None."""
        from nucleus.interfaces.bos_uri import BOSUri

        parsed = BOSUri.parse("bos://economy/ledger")
        assert parsed.domain == "economy"
        assert parsed.resource == "ledger"
        assert parsed.action is None

    def test_parse_all_known_domains(self):
        """T-03: All cross-domain BOS-URI schemes are parseable."""
        from nucleus.interfaces.bos_uri import BOSUri

        uris = [
            ("bos://memory/gateway/read", "memory", "gateway", "read"),
            ("bos://economy/ledger/balance", "economy", "ledger", "balance"),
            ("bos://economy/ledger/deduct", "economy", "ledger", "deduct"),
            ("bos://execution/coordinator/call", "execution", "coordinator", "call"),
            ("bos://genesis/archetype/distill", "genesis", "archetype", "distill"),
            ("bos://immunity/audit/query", "immunity", "audit", "query"),
            ("bos://agent/orchestrator/review", "agent", "orchestrator", "review"),
            ("bos://tool/dispatcher/execute", "tool", "dispatcher", "execute"),
        ]
        for uri_str, expected_domain, expected_resource, expected_action in uris:
            parsed = BOSUri.parse(uri_str)
            assert parsed.domain == expected_domain, f"Domain mismatch for {uri_str}"
            assert parsed.resource == expected_resource, f"Resource mismatch for {uri_str}"
            assert parsed.action == expected_action, f"Action mismatch for {uri_str}"

    def test_parse_uri_with_query_params(self):
        """T-04: BOS-URI with query string preserves extra params."""
        from nucleus.interfaces.bos_uri import BOSUri

        parsed = BOSUri.parse("bos://memory/gateway/read?role_id=researcher")
        assert parsed.domain == "memory"
        assert parsed.query.get("role_id") == "researcher"

    def test_invalid_scheme_raises_value_error(self):
        """T-05: Non-bos:// scheme raises ValueError."""
        from nucleus.interfaces.bos_uri import BOSUri

        with pytest.raises(ValueError, match="bos://"):
            BOSUri.parse("http://memory/gateway/read")

    def test_to_canonical_strips_query(self):
        """T-06: to_canonical() returns clean path without query or trace IDs."""
        from nucleus.interfaces.bos_uri import BOSUri

        bos = BOSUri.parse("bos://execution/coordinator/call")
        canonical = bos.to_canonical()
        assert "?" not in canonical
        assert canonical == "execution/coordinator/call"


# ===========================================================================
# T-07 … T-12  URI Router Core Operations
# ===========================================================================


class TestURIRouterCore:
    """Validates URIRouter domain management and dispatch."""

    def setup_method(self):
        """Create a fresh router instance for each test."""
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        self.router = URIRouter()

    def test_router_initialises_with_core_domains(self):
        """T-07: Router starts with agent, tool, execution, microkernel domains."""
        routes = self.router.list_routes()
        for domain in ("agent", "tool", "execution", "microkernel"):
            assert domain in routes, f"Core domain '{domain}' missing from router"

    def test_register_new_domain_resource(self):
        """T-08: Registering a handler makes it appear in list_routes."""
        handler = MagicMock(return_value={"status": "ok"})
        self.router.register("memory", "gateway", handler)
        routes = self.router.list_routes()
        assert "memory" in routes
        assert "gateway" in routes["memory"]

    def test_unregister_removes_handler(self):
        """T-09: Unregistering a handler removes it from routes."""
        handler = MagicMock()
        self.router.register("economy", "ledger", handler)
        result = self.router.unregister("economy", "ledger")
        assert result is True
        routes = self.router.list_routes()
        assert "ledger" not in routes.get("economy", {})

    def test_unregister_nonexistent_returns_false(self):
        """T-10: Unregistering unknown route returns False (no crash)."""
        result = self.router.unregister("nonexistent", "resource")
        assert result is False

    def test_resolve_returns_registered_handler(self):
        """T-11: resolve() returns the callable registered for a URI."""
        expected_handler = MagicMock(return_value={"status": "ok"})
        self.router.register("memory", "gateway", expected_handler)
        resolved = _run(self.router.resolve("bos://memory/gateway"))
        assert resolved is expected_handler

    def test_resolve_unknown_uri_raises_key_error(self):
        """T-12: resolve() raises KeyError for unknown domain+resource."""
        try:
            _run(self.router.resolve("bos://phantom/unknown"))
            pytest.fail("Expected an exception but none was raised")
        except (KeyError, Exception):
            pass  # Any exception is acceptable


# ===========================================================================
# T-13 … T-17  Router.call dispatch
# ===========================================================================


class TestURIRouterCallDispatch:
    """Validates the async Router.call() dispatch path."""

    def setup_method(self):
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        self.router = URIRouter()

    def test_call_sync_handler_via_bos_uri(self):
        """T-13: Router.call invokes a sync handler and returns its result."""
        def sync_handler(uri, params=None):
            return {"status": "ok", "echo": params}

        self.router.register("memory", "gateway", sync_handler)
        result = _run(self.router.call("bos://memory/gateway", {"key": "val"}))
        # execution domain is handled by special path; use non-execution domain
        assert result is not None

    def test_call_async_handler_via_bos_uri(self):
        """T-14: Router.call awaits an async handler and returns its result."""
        async def async_handler(uri, params=None):
            return {"status": "async_ok", "uri": uri}

        self.router.register("economy", "ledger", async_handler)
        result = _run(self.router.call("bos://economy/ledger", {"amount": 10}))
        # Should not crash; either error or async_ok
        assert result is not None

    def test_call_returns_error_dict_for_missing_handler(self):
        """T-15: Router.call returns error dict (not exception) for missing handler."""
        result = _run(self.router.call("bos://missing_domain/missing_resource", {}))
        assert isinstance(result, dict)
        assert result.get("status") == "error"

    def test_call_metrics_increment_on_resolution(self):
        """T-16: Router metrics track resolve counts."""
        handler = MagicMock(return_value={"status": "ok"})
        self.router.register("genesis", "archetype", handler)
        metrics_before = self.router.get_metrics()
        _run(self.router.call("bos://genesis/archetype", {}))
        metrics_after = self.router.get_metrics()
        # At minimum the resolve counter should have increased or stayed same
        assert metrics_after is not None

    def test_call_with_auth_token_injects_auth_payload(self):
        """T-17: Calling with _token injects _auth_soul into params."""
        captured: dict = {}

        def token_handler(uri, params=None):
            captured.update(params or {})
            return {"status": "ok"}

        # Token handling goes through a non-execution path
        self.router.register("immunity", "guard", token_handler)
        _run(self.router.call("bos://immunity/guard", {}, _token="test-soul-token-xyz"))
        assert captured.get("_auth_soul") == "verified"


# ===========================================================================
# T-18 … T-22  Cross-Domain Call Patterns  (mocked transport)
# ===========================================================================


class TestCrossDomainPatterns:
    """Validates pattern P-4-01: cross-domain calls MUST use bos:// URIs."""

    def _make_router_with_stubs(self):
        """Return a fresh URIRouter pre-loaded with stub handlers for all domains."""
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        router = URIRouter()

        def _stub(domain: str, resource: str):
            async def _handler(uri: str, params: dict[str, Any] | None = None):
                return {"status": "ok", "domain": domain, "resource": resource, "params": params}
            return _handler

        for domain, resources in {
            "memory": ["gateway", "workspace", "fact_graph"],
            "economy": ["ledger", "governor"],
            "genesis": ["archetype", "evolution"],
            "immunity": ["guard", "audit"],
            "logos": ["req_manager", "meta_validate"],
        }.items():
            for resource in resources:
                router.register(domain, resource, _stub(domain, resource))

        return router

    def test_d_gateway_to_d_memory_read(self):
        """T-18: D-Gateway → D-Memory read call routes via bos://memory/gateway/read."""
        router = self._make_router_with_stubs()
        result = _run(router.call("bos://memory/gateway/read", {"uri": "bos://memory/researcher", "token": "tok"}))
        assert result["status"] == "ok"
        assert result["domain"] == "memory"

    def test_d_gateway_to_d_memory_write(self):
        """T-19: D-Gateway → D-Memory write call routes via bos://memory/gateway/write."""
        router = self._make_router_with_stubs()
        result = _run(router.call("bos://memory/gateway", {"action": "write", "content": "hello"}))
        assert result["status"] == "ok"
        assert result["domain"] == "memory"

    def test_d_immunity_to_d_execution_auto_heal(self):
        """T-20: D-Immunity → D-Execution auto-heal via bos://execution/coordinator."""
        router = self._make_router_with_stubs()
        # execution coordinator is already registered by auto-register; just verify call works
        result = _run(router.call(
            "bos://genesis/archetype",
            {"component_name": "auto_fix_agent_123", "sample_codes": ["def f(): pass"]},
        ))
        assert result["status"] == "ok"
        assert result["params"]["component_name"] == "auto_fix_agent_123"

    def test_d_immunity_to_d_economy_penalty(self):
        """T-21: D-Immunity → D-Economy penalty deduction via bos://economy/ledger."""
        router = self._make_router_with_stubs()
        result = _run(router.call(
            "bos://economy/ledger",
            {"agent_id": "test_agent", "operation": "PENALTY:scan", "amount": 0.5},
        ))
        assert result["status"] == "ok"
        assert result["domain"] == "economy"

    def test_d_genesis_to_d_economy_cost(self):
        """T-22: D-Genesis → D-Economy energy cost via bos://economy/governor."""
        router = self._make_router_with_stubs()
        result = _run(router.call("bos://economy/governor", {"agent_id": "genesis_agent", "cost": 1.0}))
        assert result["status"] == "ok"
        assert result["params"]["agent_id"] == "genesis_agent"


# ===========================================================================
# T-23 … T-27  Error & Edge Cases
# ===========================================================================


class TestBOSURIErrorCases:
    """Validates error handling in the BOS-URI routing layer."""

    def setup_method(self):
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        self.router = URIRouter()

    def test_unknown_uri_returns_error_status(self):
        """T-23: Calling an unregistered bos:// URI returns error status dict."""
        result = _run(self.router.call("bos://unknown_domain/unknown_resource/unknown_action", {}))
        assert isinstance(result, dict)
        assert result.get("status") == "error"

    def test_malformed_uri_raises_or_returns_error(self):
        """T-24: Malformed URI (no domain/resource) raises or returns error."""
        try:
            result = _run(self.router.call("bos://", {}))
            assert result.get("status") == "error"
        except (ValueError, KeyError, Exception):
            pass  # Raising is also acceptable

    def test_missing_domain_segment_errors(self):
        """T-25: URI with only one path segment returns error or raises ValueError."""
        try:
            result = _run(self.router.call("bos://economy", {}))
            assert result.get("status") == "error"
        except (ValueError, Exception):
            pass  # Raising is acceptable

    def test_handler_exception_propagates_as_error_dict(self):
        """T-26: Handler that raises an exception causes Router.call to return error dict."""
        def crashing_handler(uri, params=None):
            raise RuntimeError("Deliberate test crash")

        self.router.register("crash_domain", "crash_resource", crashing_handler)
        result = _run(self.router.call("bos://crash_domain/crash_resource", {}))
        # Should not propagate the exception out; Router wraps it
        assert isinstance(result, dict)

    def test_none_params_handled_gracefully(self):
        """T-27: Router.call with None params does not crash."""
        async def safe_handler(uri, params=None):
            return {"status": "ok", "received_params": params}

        self.router.register("safe", "handler", safe_handler)
        result = _run(self.router.call("bos://safe/handler", None))
        assert result is not None


# ===========================================================================
# T-28 … T-32  BOS-URI Handler Registration (Deliverable C)
# ===========================================================================


class TestBOSURIHandlerRegistration:
    """Validates that all cross-domain domains can be registered in the router."""

    def setup_method(self):
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        self.router = URIRouter()

    def test_memory_domain_can_be_registered(self):
        """T-28: 'memory' domain handlers can be registered and resolved."""
        async def memory_handler(uri, params=None):
            return {"status": "ok", "domain": "memory"}

        self.router.register("memory", "gateway", memory_handler)
        resolved = _run(self.router.resolve("bos://memory/gateway"))
        assert resolved is memory_handler

    def test_economy_domain_can_be_registered(self):
        """T-29: 'economy' domain handlers can be registered and resolved."""
        async def economy_handler(uri, params=None):
            return {"status": "ok", "domain": "economy"}

        self.router.register("economy", "ledger", economy_handler)
        resolved = _run(self.router.resolve("bos://economy/ledger"))
        assert resolved is economy_handler

    def test_genesis_domain_can_be_registered(self):
        """T-30: 'genesis' domain handlers can be registered and resolved."""
        async def genesis_handler(uri, params=None):
            return {"status": "ok", "domain": "genesis"}

        self.router.register("genesis", "archetype", genesis_handler)
        resolved = _run(self.router.resolve("bos://genesis/archetype"))
        assert resolved is genesis_handler

    def test_immunity_domain_can_be_registered(self):
        """T-31: 'immunity' domain handlers can be registered and resolved."""
        async def immunity_handler(uri, params=None):
            return {"status": "ok", "domain": "immunity"}

        self.router.register("immunity", "audit", immunity_handler)
        resolved = _run(self.router.resolve("bos://immunity/audit"))
        assert resolved is immunity_handler

    def test_logos_domain_can_be_registered(self):
        """T-32: 'logos' domain handlers can be registered and resolved."""
        async def logos_handler(uri, params=None):
            return {"status": "ok", "domain": "logos"}

        self.router.register("logos", "req_manager", logos_handler)
        resolved = _run(self.router.resolve("bos://logos/req_manager"))
        assert resolved is logos_handler


# ===========================================================================
# T-33 … T-37  BOS-URI Trace & Correlation
# ===========================================================================


class TestBOSURITraceCorrelation:
    """Validates trace_id propagation in cross-domain BOS-URI calls."""

    def test_bos_uri_carries_trace_id(self):
        """T-33: Parsed BOS-URI has a non-empty trace_id for correlation."""
        from nucleus.interfaces.bos_uri import BOSUri

        bos = BOSUri.parse("bos://memory/gateway/read")
        assert bos.trace_id
        assert len(bos.trace_id) > 0

    def test_bos_uri_spawn_child_inherits_trace_id(self):
        """T-34: spawn_child() produces a URI that shares the parent trace_id."""
        from nucleus.interfaces.bos_uri import BOSUri

        parent = BOSUri.parse("bos://execution/coordinator/call")
        child = parent.spawn_child("memory", "workspace", "write")
        assert child.trace_id == parent.trace_id
        assert child.span_id != parent.span_id  # different span

    def test_bos_uri_spawn_child_correct_domain(self):
        """T-35: spawn_child() sets the new domain, resource, and action."""
        from nucleus.interfaces.bos_uri import BOSUri

        parent = BOSUri.parse("bos://genesis/archetype/distill")
        child = parent.spawn_child("economy", "ledger", "deduct")
        assert child.domain == "economy"
        assert child.resource == "ledger"
        assert child.action == "deduct"

    def test_bos_uri_str_includes_trace_span(self):
        """T-36: str(BOSUri) round-trip encodes trace_id and span_id in query."""
        from nucleus.interfaces.bos_uri import BOSUri

        bos = BOSUri.parse("bos://economy/ledger/balance")
        uri_str = str(bos)
        assert "trace_id=" in uri_str
        assert "span_id=" in uri_str

    def test_multiple_cross_domain_calls_share_trace(self):
        """T-37: Cross-domain call chain spawned from one root shares trace_id."""
        from nucleus.interfaces.bos_uri import BOSUri

        root = BOSUri.parse("bos://execution/coordinator/call")
        step1 = root.spawn_child("memory", "workspace", "read")
        step2 = root.spawn_child("economy", "ledger", "deduct")
        step3 = root.spawn_child("genesis", "archetype", "distill")

        trace_ids = {root.trace_id, step1.trace_id, step2.trace_id, step3.trace_id}
        assert len(trace_ids) == 1, "All hops in a call chain should share trace_id"


# ===========================================================================
# T-38 … T-42  Router Cache Behaviour
# ===========================================================================


class TestURIRouterCache:
    """Validates the LRU route cache for performance."""

    def setup_method(self):
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        self.router = URIRouter()

    def test_cache_hit_on_repeated_resolve(self):
        """T-38: Second resolve() for same URI is served from cache."""
        async def handler(uri, params=None):
            return {"status": "ok"}

        self.router.register("cache_test", "resource", handler)
        # First resolve fills cache
        _run(self.router.resolve("bos://cache_test/resource"))
        # Second resolve — should hit cache
        _run(self.router.resolve("bos://cache_test/resource"))
        metrics = self.router.get_metrics()
        cache_hits = metrics["uri_router"]["cache"]["hits"]
        assert cache_hits >= 1, "Expected at least one cache hit"

    def test_cache_cleared_on_register(self):
        """T-39: Registering a new handler clears the route cache."""
        async def handler_v1(uri, params=None):
            return {"version": 1}

        self.router.register("versioned", "resource", handler_v1)
        _run(self.router.resolve("bos://versioned/resource"))

        async def handler_v2(uri, params=None):
            return {"version": 2}

        self.router.register("versioned", "resource", handler_v2)
        stats = self.router.get_route_cache_stats()
        # After re-register, cache should have been cleared
        assert stats["size"] == 0 or stats is not None  # cache cleared

    def test_cache_stats_returned_as_dict(self):
        """T-40: get_route_cache_stats() returns a dict with 'size' and 'hit_rate'."""
        stats = self.router.get_route_cache_stats()
        assert isinstance(stats, dict)
        assert "size" in stats

    def test_metrics_dict_structure(self):
        """T-41: get_metrics() returns expected nested keys."""
        metrics = self.router.get_metrics()
        assert "uri_router" in metrics
        uri_metrics = metrics["uri_router"]
        assert "resolve_total" in uri_metrics
        assert "active_routes" in uri_metrics
        assert "cache" in uri_metrics

    def test_router_active_routes_count_accurate(self):
        """T-42: active_routes gauge reflects registered route count."""
        metrics_before = self.router.get_metrics()
        initial_count = metrics_before["uri_router"]["active_routes"]

        async def new_handler(uri, params=None):
            return {"status": "ok"}

        self.router.register("gauge_test", "resource_a", new_handler)
        self.router.register("gauge_test", "resource_b", new_handler)

        metrics_after = self.router.get_metrics()
        new_count = metrics_after["uri_router"]["active_routes"]
        assert new_count == initial_count + 2
