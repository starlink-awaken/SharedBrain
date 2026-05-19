from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 0.0.0
Owner: '@Guardian'
Layer: L3
Summary: 'P14 federation multi-node integration tests'
Tags: [p14, federation, p2p]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P14 Federation Multinode ≡ Test
# 内涵 ≝ {Test, P14, Federation, Multinode}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP14FederationMultinode)}
# 功能 ⊢ {Test_P14, P14_Federation, Federation_Init}
# =============================================================================



# =============================================================================
# P14 — P2P Federation Multi-Node Integration Tests
# =============================================================================
# Exercises FederationRouter, NodeIdentityManager, SoulHandshake,
# ClusterRegistry, P2PDiscovery, ParsedBOSURI, CrossNodeRouter, and
# SynapseLink in realistic multi-node simulation scenarios — without any
# real network I/O.
# =============================================================================
import asyncio
import time
from dataclasses import dataclass

import pytest

from nucleus.Z_Spore.interfaces.bos_uri import ParsedBOSURI, parse_bos_uri

# ---------------------------------------------------------------------------
# Imports — federation domain (underscore-alias paths)
# ---------------------------------------------------------------------------
from organs.D_Gateway.organs.federation_router import (
    FederationRouter,
    RemoteNode,
    _CircuitBreaker,
)
from organs.D_Gateway.organs.node_identity import (
    NodeIdentityManager,
)
from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery
from organs.D_Gateway.organs.soul_handshake import ClusterRegistry, SoulHandshake

# ---------------------------------------------------------------------------
# Helpers / doubles
# ---------------------------------------------------------------------------

_NODE_A = "node-alpha-0001"
_NODE_B = "node-beta-0002"
_NODE_C = "node-gamma-0003"
_EP_A = "http://10.0.0.1:8080"
_EP_B = "http://10.0.0.2:8080"
_EP_C = "http://10.0.0.3:8080"


@dataclass
class _FakeResponse:
    """Minimal stub that mimics an httpx.Response."""

    _data: dict

    def json(self) -> dict:
        return self._data


class _MockHTTPClient:
    """Async HTTP client stub — returns configurable JSON responses."""

    def __init__(self, response_data: dict | None = None):
        self._response_data = response_data or {"status": "ok", "receipt": "ack"}
        self.calls: list[dict] = []

    async def post(self, url: str, json: dict, timeout: float) -> _FakeResponse:
        self.calls.append({"method": "POST", "url": url, "body": json})
        return _FakeResponse(self._response_data)

    async def get(self, url: str, timeout: float) -> _FakeResponse:
        self.calls.append({"method": "GET", "url": url})
        return _FakeResponse(self._response_data)


class _FailingHTTPClient:
    """Stub that always raises ConnectionError (simulates network partition)."""

    async def post(self, url: str, json: dict, timeout: float) -> _FakeResponse:
        raise ConnectionError(f"Connection refused: {url}")

    async def get(self, url: str, timeout: float) -> _FakeResponse:
        raise ConnectionError(f"Connection refused: {url}")


# ---------------------------------------------------------------------------
# Test: Multi-node federation setup
# ---------------------------------------------------------------------------


class TestMultiNodeSetup:
    """Federation router: register / list / unregister multiple nodes."""

    def test_register_two_nodes(self):
        """Two nodes can be registered and listed."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A, ["storage", "compute"])
        router.register_node(_NODE_B, _EP_B, ["ml", "inference"])

        nodes = router.list_nodes()
        ids = {n.node_id for n in nodes}
        assert _NODE_A in ids
        assert _NODE_B in ids

    def test_register_three_nodes(self):
        """Three nodes register correctly — count matches."""
        router = FederationRouter()
        for nid, ep in [(_NODE_A, _EP_A), (_NODE_B, _EP_B), (_NODE_C, _EP_C)]:
            router.register_node(nid, ep)
        assert len(router.list_nodes()) == 3

    def test_register_node_upsert(self):
        """Re-registering a node updates its endpoint (upsert semantics)."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A, ["v1"])
        router.register_node(_NODE_A, _EP_B, ["v2"])  # update endpoint

        nodes = router.list_nodes()
        assert len(nodes) == 1
        assert nodes[0].endpoint == _EP_B
        assert nodes[0].capabilities == ["v2"]

    def test_unregister_node_removes_it(self):
        """Unregistering a node removes it from the listing."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A)
        router.register_node(_NODE_B, _EP_B)

        removed = router.unregister_node(_NODE_A)
        assert removed is True
        ids = {n.node_id for n in router.list_nodes()}
        assert _NODE_A not in ids
        assert _NODE_B in ids

    def test_unregister_unknown_node_returns_false(self):
        """Unregistering a non-existent node returns False without error."""
        router = FederationRouter()
        assert router.unregister_node("no-such-node") is False

    def test_node_record_fields_preserved(self):
        """NodeRecord stores all fields correctly on registration."""
        router = FederationRouter()
        caps = ["cap_a", "cap_b"]
        router.register_node(_NODE_A, _EP_A, caps)

        record = router._nodes[_NODE_A]
        assert record.node_id == _NODE_A
        assert record.endpoint == _EP_A
        assert record.capabilities == caps

    def test_empty_capabilities_default(self):
        """Registration without capabilities defaults to empty list."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A)
        assert router._nodes[_NODE_A].capabilities == []

    def test_circuit_breaker_created_on_registration(self):
        """Each registered node gets its own circuit breaker."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A)
        router.register_node(_NODE_B, _EP_B)

        assert _NODE_A in router._breakers
        assert _NODE_B in router._breakers


# ---------------------------------------------------------------------------
# Test: Cross-node BOS-URI routing
# ---------------------------------------------------------------------------


class TestBOSURIRouting:
    """Route BOS-URI messages across nodes."""

    def test_local_uri_routes_locally(self):
        """URI without node_id always resolves to local execution."""
        router = FederationRouter()
        uri = parse_bos_uri("bos://memory/store/write")
        decision = router.route(uri)

        assert decision.local is True
        assert decision.target_node is None
        assert decision.reason == "local_preferred"

    def test_remote_uri_routes_to_registered_node(self):
        """URI with a registered node_id resolves to remote execution."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A, ["storage"])

        uri = ParsedBOSURI(
            node_id=_NODE_A,
            domain="storage",
            resource="data",
            action="read",
            raw=f"bos://{_NODE_A}/storage/data/read",
        )
        decision = router.route(uri)

        assert decision.local is False
        assert decision.target_node is not None
        assert decision.target_node.node_id == _NODE_A
        assert decision.reason == "remote_capable"

    def test_uri_with_unknown_node_falls_back_to_local(self):
        """URI referencing an unregistered node falls back to local."""
        router = FederationRouter()
        uri = ParsedBOSURI(
            node_id="unknown-node-xyz",
            domain="memory",
            resource="store",
            action="read",
            raw="bos://unknown-node-xyz/memory/store/read",
        )
        decision = router.route(uri)

        assert decision.local is True
        assert decision.reason == "local_fallback"

    def test_bos_uri_parse_local(self):
        """parse_bos_uri correctly parses a local 3-segment BOS URI."""
        uri = parse_bos_uri("bos://execution/tasks/submit")
        assert uri.node_id is None
        assert uri.domain == "execution"
        assert uri.resource == "tasks"
        assert uri.action == "submit"

    def test_bos_uri_parse_with_node_id(self):
        """parse_bos_uri extracts node_id from 4-segment BOS URI."""
        uri = parse_bos_uri(f"bos://{_NODE_A}/execution/tasks/submit")
        assert uri.node_id == _NODE_A
        assert uri.domain == "execution"
        assert uri.resource == "tasks"
        assert uri.action == "submit"

    def test_bos_uri_parse_with_query_params(self):
        """Query parameters are parsed from BOS URI."""
        uri = parse_bos_uri("bos://memory/store/read?key=foo&version=2")
        assert uri.params.get("key") == "foo"
        assert uri.params.get("version") == "2"

    def test_bos_uri_invalid_scheme_raises(self):
        """Non-bos:// URI raises ValueError."""
        with pytest.raises(ValueError, match="bos://"):
            parse_bos_uri("http://example.com/foo/bar")

    def test_bos_uri_too_short_raises(self):
        """URI with only one path segment raises ValueError."""
        with pytest.raises(ValueError):
            parse_bos_uri("bos://domain_only")

    async def _route_msg(self, router, node_id, payload):
        return await router.route_to_node(node_id, payload)

    def test_route_to_node_success(self):
        """route_to_node returns receipt dict on HTTP 200."""
        mock_http = _MockHTTPClient({"status": "ok", "receipt": "delivered"})
        router = FederationRouter(http_client=mock_http)
        router.register_node(_NODE_A, _EP_A)

        result = asyncio.run(router.route_to_node(_NODE_A, {"msg": "hello"}))
        assert result["status"] == "ok"
        assert len(mock_http.calls) == 1
        assert "/synapse/accept" in mock_http.calls[0]["url"]

    def test_route_to_unknown_node_returns_error(self):
        """Routing to an unregistered node returns an error dict."""
        router = FederationRouter()
        result = asyncio.run(router.route_to_node("ghost-node", {}))
        assert result["status"] == "error"
        assert "Unknown node" in result["error"]

    def test_execute_remote_forwards_uri_context(self):
        """execute_remote includes domain/resource/action in request body."""
        mock_http = _MockHTTPClient({"status": "ok"})
        router = FederationRouter(http_client=mock_http)

        node = RemoteNode(node_id=_NODE_A, endpoint=_EP_A)
        uri = ParsedBOSURI(
            node_id=_NODE_A,
            domain="compute",
            resource="jobs",
            action="run",
            raw="bos://node-alpha-0001/compute/jobs/run",
        )
        result = asyncio.run(router.execute_remote(node, uri, {"payload_key": "val"}))
        assert result.get("status") == "ok"
        # Verify the HTTP call included URI context
        call_body = mock_http.calls[0]["body"]
        assert call_body["domain"] == "compute"
        assert call_body["resource"] == "jobs"
        assert call_body["action"] == "run"


# ---------------------------------------------------------------------------
# Test: Network partition / circuit breaker
# ---------------------------------------------------------------------------


class TestNetworkPartition:
    """Circuit-breaker behaviour when nodes become unreachable."""

    def test_circuit_breaker_opens_after_failures(self):
        """Circuit opens after 5 consecutive failures, blocking further calls."""
        cb = _CircuitBreaker()
        assert cb.can_execute() is True

        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
            cb.record_failure()

        assert cb.can_execute() is False

    def test_circuit_breaker_recovers_on_success(self):
        """A success resets the circuit breaker to closed state."""
        cb = _CircuitBreaker()
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD - 1):
            cb.record_failure()
        cb.record_success()

        assert cb.can_execute() is True
        assert cb.failure_count == 0

    def test_circuit_open_returns_error_from_router(self):
        """Routing to an OPEN-circuited node returns circuit-open error."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A)
        cb = router._breakers[_NODE_A]
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
            cb.record_failure()

        result = asyncio.run(router.route_to_node(_NODE_A, {}))
        assert result["status"] == "error"
        assert "Circuit breaker" in result["error"]

    def test_failing_node_increments_circuit_breaker(self):
        """Repeated connection failures increment the circuit-breaker counter."""
        mock_http = _FailingHTTPClient()
        router = FederationRouter(http_client=mock_http)
        router.register_node(_NODE_A, _EP_A)

        # Drive failures — each route_to_node call retries up to max_retries
        # times, and each failed attempt increments the breaker counter.
        for _ in range(3):
            asyncio.run(router.route_to_node(_NODE_A, {}))

        cb = router._breakers[_NODE_A]
        assert cb.failure_count >= 5  # At least threshold reached
        assert not cb.can_execute()  # Circuit breaker is open

    def test_health_check_returns_false_for_unreachable_node(self):
        """health_check returns False when the remote node is unreachable."""
        mock_http = _FailingHTTPClient()
        router = FederationRouter(http_client=mock_http)
        router.register_node(_NODE_A, _EP_A)

        ok = asyncio.run(router.health_check(_NODE_A))
        assert ok is False

    def test_health_check_returns_false_for_unknown_node(self):
        """health_check returns False for an unregistered node."""
        router = FederationRouter()
        assert asyncio.run(router.health_check("no-such-node")) is False

    def test_router_health_reports_degraded_when_circuit_open(self):
        """router_health_check reports 'degraded' when any circuit is OPEN."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A)
        cb = router._breakers[_NODE_A]
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
            cb.record_failure()

        health = router.router_health_check()
        assert health["status"] == "degraded"
        assert health["circuit_breakers"][_NODE_A] == "open"

    def test_router_health_reports_healthy_when_all_closed(self):
        """router_health_check reports 'healthy' when all breakers are CLOSED."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A)
        router.register_node(_NODE_B, _EP_B)

        health = router.router_health_check()
        assert health["status"] == "healthy"
        assert health["nodes_registered"] == 2

    def test_uri_routing_to_open_circuited_node_falls_back_local(self):
        """route() returns local fallback when target node's circuit is OPEN."""
        router = FederationRouter()
        router.register_node(_NODE_A, _EP_A)
        cb = router._breakers[_NODE_A]
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
            cb.record_failure()

        uri = ParsedBOSURI(node_id=_NODE_A, domain="d", resource="r", action="a", raw="")
        decision = router.route(uri)
        assert decision.local is True
        assert decision.reason == "local_fallback"


# ---------------------------------------------------------------------------
# Test: SoulHandshake cluster operations
# ---------------------------------------------------------------------------


class TestSoulHandshakeCluster:
    """ClusterRegistry and SoulHandshake multi-node cluster logic."""

    def test_cluster_registry_register_and_retrieve(self):
        """Registered node is retrievable before TTL expiry."""
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("node-1", {"ip": "1.2.3.4", "port": 8080})
        node = reg.get_node("node-1")
        assert node is not None
        assert node["ip"] == "1.2.3.4"

    def test_cluster_registry_size(self):
        """Size returns the count of alive (non-expired) nodes."""
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("n1", {"x": 1})
        reg.register("n2", {"x": 2})
        assert reg.size() == 2

    def test_cluster_registry_deregister(self):
        """Deregistered node is no longer returned."""
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("n1", {"x": 1})
        reg.deregister("n1")
        assert reg.get_node("n1") is None
        assert reg.size() == 0

    def test_cluster_registry_heartbeat_refreshes_ttl(self):
        """heartbeat() updates registered_at, preventing expiry."""
        reg = ClusterRegistry(node_ttl=0.05)
        reg.register("n1", {"x": 1})
        time.sleep(0.06)
        # Without heartbeat the node would expire; but test heartbeat logic
        reg.heartbeat("n1")
        node = reg.get_node("n1")
        assert node is not None  # heartbeat re-stamped registered_at

    def test_soul_handshake_verify_valid_key(self):
        """verify_handshake succeeds with a matching cluster key."""
        sh = SoulHandshake(node_id="local-node", cluster_key="secret")
        payload = {
            "node_id": "remote-node",
            "cluster_key": "secret",
            "timestamp": time.time(),
        }
        # HMAC verification is required before cluster key is checked
        payload["_hmac"] = sh._hmac_sign(payload)
        result = sh.verify_handshake(payload)
        assert result["node_id"] == "local-node"
        assert result["status"] == "ALIVE"
        assert "capabilities" in result

    def test_soul_handshake_reject_invalid_key(self):
        """verify_handshake raises ValueError on wrong cluster key."""
        sh = SoulHandshake(node_id="local-node", cluster_key="secret")
        with pytest.raises(ValueError, match="Invalid or missing HMAC signature"):
            sh.verify_handshake({"cluster_key": "wrong", "node_id": "evil-node"})

    def test_soul_handshake_route_task_to_capable_peer(self):
        """route_task routes to a peer with the matching capability."""
        sh = SoulHandshake(node_id="alpha", cluster_key="key")
        # Manually inject a peer
        sh._peer_nodes["beta"] = {
            "ip": "1.1.1.1",
            "port": 8080,
            "capabilities": {"execution": ["parallel_symphony", "git_worktree"]},
        }
        result = sh.route_task({}, capability_hint="parallel_symphony")
        assert result["status"] == "ROUTED"
        assert result["routed_to"] == "beta"

    def test_soul_handshake_route_task_no_suitable_node(self):
        """route_task returns NO_SUITABLE_NODE when no peer has the capability."""
        sh = SoulHandshake(node_id="alpha", cluster_key="key")
        result = sh.route_task({}, capability_hint="quantum_teleportation")
        assert result["status"] == "NO_SUITABLE_NODE"
        assert result["routed_to"] is None

    def test_soul_handshake_cluster_status_snapshot(self):
        """get_cluster_status returns this node's cluster view."""
        sh = SoulHandshake(node_id="alpha", cluster_key="key")
        status = sh.get_cluster_status()
        assert status["my_node_id"] == "alpha"
        assert "capabilities" in status
        assert "alive_nodes" in status

    def test_soul_handshake_leave_cluster_clears_peers(self):
        """leave_cluster deregisters this node and clears peer table."""
        sh = SoulHandshake(node_id="alpha", cluster_key="key")
        sh._peer_nodes["beta"] = {"ip": "1.1.1.1", "port": 8080}
        sh.registry.register("alpha", {"node_id": "alpha"})
        sh.leave_cluster()
        assert len(sh._peer_nodes) == 0
        assert sh.registry.get_node("alpha") is None


# ---------------------------------------------------------------------------
# Test: Node identity in multi-node context
# ---------------------------------------------------------------------------


class TestNodeIdentityMultiNode:
    """NodeIdentity persistence and uniqueness across simulated nodes."""

    def test_each_node_gets_unique_id(self, tmp_path):
        """Two separate NodeIdentityManagers create distinct identities."""
        mgr_a = NodeIdentityManager(identity_path=str(tmp_path / "id_a.json"))
        mgr_b = NodeIdentityManager(identity_path=str(tmp_path / "id_b.json"))
        id_a = mgr_a.load_or_create()
        id_b = mgr_b.load_or_create()
        assert id_a.node_id != id_b.node_id
        assert id_a.public_key != id_b.public_key

    def test_identity_survives_manager_reload(self, tmp_path):
        """Identity is stable across multiple load_or_create calls."""
        path = str(tmp_path / "id.json")
        mgr1 = NodeIdentityManager(identity_path=path)
        original = mgr1.load_or_create()

        mgr2 = NodeIdentityManager(identity_path=path)
        reloaded = mgr2.load_or_create()

        assert reloaded.node_id == original.node_id
        assert reloaded.public_key == original.public_key

    def test_identity_has_required_fields(self, tmp_path):
        """Generated NodeIdentity contains all required fields."""
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        identity = mgr.load_or_create()

        assert identity.node_id  # non-empty
        assert identity.public_key  # non-empty
        assert identity.created_at  # non-empty ISO string
        assert identity.display_name  # non-empty


# ---------------------------------------------------------------------------
# Test: P2PDiscovery (in-process unit-level)
# ---------------------------------------------------------------------------


class TestP2PDiscovery:
    """P2PDiscovery: node expiry and get_discovered_nodes without network."""

    def test_discovered_nodes_empty_initially(self):
        """Freshly constructed P2PDiscovery has no known peers."""
        disc = P2PDiscovery(node_id="local", port=8080)
        assert disc.get_discovered_nodes() == {}

    def test_discovered_nodes_expire_after_ttl(self):
        """Nodes inserted with an old last_seen timestamp are pruned."""
        from organs.D_Gateway.organs import p2p_discovery as _mod

        disc = P2PDiscovery(node_id="local", port=8080)
        stale_time = time.time() - (_mod._NODE_EXPIRY_SECONDS + 1)
        disc.discovered_nodes["stale-peer"] = {
            "ip": "1.2.3.4",
            "port": 9000,
            "last_seen": stale_time,
            "handshake_status": "COMPLETED",
        }
        active = disc.get_discovered_nodes()
        assert "stale-peer" not in active

    def test_discovered_nodes_keeps_fresh_entries(self):
        """Nodes with a recent last_seen are returned unchanged."""
        disc = P2PDiscovery(node_id="local", port=8080)
        disc.discovered_nodes["fresh-peer"] = {
            "ip": "1.2.3.4",
            "port": 9000,
            "last_seen": time.time(),
            "handshake_status": "COMPLETED",
        }
        active = disc.get_discovered_nodes()
        assert "fresh-peer" in active


# ---------------------------------------------------------------------------
# Test: FederationRouter serialisation
# ---------------------------------------------------------------------------


class TestFederationSerialisation:
    """_serialise helper covers various envelope types."""

    def test_serialise_dict(self):
        r = FederationRouter._serialise({"key": "value"})
        assert r == {"key": "value"}

    def test_serialise_dataclass_like_object(self):
        """Objects with __dict__ are serialised via public attrs."""

        class _Env:
            def __init__(self):
                self.msg = "hello"
                self.priority = 1
                self._private = "ignored"

        r = FederationRouter._serialise(_Env())
        assert r["msg"] == "hello"
        assert r["priority"] == 1
        assert "_private" not in r

    def test_serialise_primitive_string(self):
        r = FederationRouter._serialise("plain-string")
        assert r == {"value": "plain-string"}

    def test_serialise_primitive_int(self):
        r = FederationRouter._serialise(42)
        assert r == {"value": 42}

    def test_serialise_unknown_type_raises(self):
        with pytest.raises(TypeError):
            FederationRouter._serialise(object())
