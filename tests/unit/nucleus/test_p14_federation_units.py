from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 0.0.0
Owner: '@Guardian'
Layer: L3
Summary: 'P14 federation unit tests — individual class contracts'
Tags: [p14, federation, unit]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P14 Federation Units ≡ Test
# 内涵 ≝ {Test, P14, Federation, Units}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP14FederationUnits)}
# 功能 ⊢ {Test_P14, P14_Federation, Federation_Init}
# =============================================================================



# =============================================================================
# P14 — Federation Unit Tests (nucleus)
# Contracts for NodeIdentity, NodeRecord, RemoteNode, RoutingDecision,
# _CircuitBreaker, ClusterRegistry, ParsedBOSURI, NodeIdentityManager.
# =============================================================================
import time
import uuid

import pytest

from nucleus.Z_Spore.interfaces.bos_uri import parse_bos_uri
from organs.D_Gateway.organs.federation_router import (
    NodeRecord,
    RemoteNode,
    RoutingDecision,
    _CircuitBreaker,
)
from organs.D_Gateway.organs.node_identity import (
    NodeIdentity,
    NodeIdentityManager,
    _generate_ed25519_keypair,
)
from organs.D_Gateway.organs.soul_handshake import ClusterRegistry

# ---------------------------------------------------------------------------
# NodeIdentity dataclass
# ---------------------------------------------------------------------------


class TestNodeIdentityDataclass:
    """NodeIdentity field contract."""

    def _make(self, **kw) -> NodeIdentity:
        defaults = {
            "node_id": str(uuid.uuid4()),
            "public_key": "pubkey==",
            "created_at": "2024-01-01T00:00:00+00:00",
            "display_name": "test-node",
        }
        defaults.update(kw)
        return NodeIdentity(**defaults)

    def test_to_dict_contains_all_fields(self):
        """to_dict() serialises all four fields."""
        identity = self._make()
        d = identity.to_dict()
        assert set(d.keys()) == {"node_id", "public_key", "created_at", "display_name"}

    def test_from_dict_round_trip(self):
        """from_dict(to_dict(x)) round-trips losslessly."""
        identity = self._make()
        restored = NodeIdentity.from_dict(identity.to_dict())
        assert restored.node_id == identity.node_id
        assert restored.public_key == identity.public_key
        assert restored.created_at == identity.created_at
        assert restored.display_name == identity.display_name

    def test_from_dict_missing_display_name_defaults_empty(self):
        """from_dict tolerates a missing display_name field."""
        data = {
            "node_id": str(uuid.uuid4()),
            "public_key": "pk",
            "created_at": "2024-01-01T00:00:00+00:00",
        }
        identity = NodeIdentity.from_dict(data)
        assert identity.display_name == ""

    def test_node_id_is_preserved(self):
        nid = str(uuid.uuid4())
        identity = self._make(node_id=nid)
        assert identity.node_id == nid

    def test_public_key_preserved(self):
        identity = self._make(public_key="AAAA==")
        assert identity.public_key == "AAAA=="


# ---------------------------------------------------------------------------
# NodeIdentityManager
# ---------------------------------------------------------------------------


class TestNodeIdentityManager:
    """NodeIdentityManager load / create / persist contract."""

    def test_load_or_create_returns_identity(self, tmp_path):
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        identity = mgr.load_or_create()
        assert isinstance(identity, NodeIdentity)

    def test_load_or_create_is_idempotent(self, tmp_path):
        """Calling load_or_create twice on the same manager returns the same object."""
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        id1 = mgr.load_or_create()
        id2 = mgr.load_or_create()
        assert id1.node_id == id2.node_id

    def test_identity_file_created_on_disk(self, tmp_path):
        path = tmp_path / "id.json"
        mgr = NodeIdentityManager(identity_path=str(path))
        mgr.load_or_create()
        assert path.exists()

    def test_get_returns_none_before_load(self, tmp_path):
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        assert mgr.get() is None

    def test_get_returns_identity_after_load(self, tmp_path):
        mgr = NodeIdentityManager(identity_path=str(tmp_path / "id.json"))
        mgr.load_or_create()
        assert mgr.get() is not None

    def test_generate_ed25519_keypair_returns_base64_strings(self):
        """_generate_ed25519_keypair returns two non-empty base64 strings."""
        priv, pub = _generate_ed25519_keypair()
        assert isinstance(priv, str) and len(priv) > 0
        assert isinstance(pub, str) and len(pub) > 0
        # Must be valid base64
        import base64

        base64.b64decode(priv)
        base64.b64decode(pub)


# ---------------------------------------------------------------------------
# NodeRecord
# ---------------------------------------------------------------------------


class TestNodeRecord:
    """NodeRecord dataclass contract."""

    def test_noderecord_defaults(self):
        """NodeRecord sets registered_at automatically."""
        before = time.time()
        rec = NodeRecord(node_id="n1", endpoint="http://1.1.1.1:8080")
        after = time.time()
        assert before <= rec.registered_at <= after

    def test_noderecord_capabilities_default_empty(self):
        rec = NodeRecord(node_id="n1", endpoint="http://1.1.1.1:8080")
        assert rec.capabilities == []

    def test_noderecord_stores_custom_capabilities(self):
        rec = NodeRecord(node_id="n1", endpoint="http://ep", capabilities=["a", "b"])
        assert rec.capabilities == ["a", "b"]


# ---------------------------------------------------------------------------
# RemoteNode
# ---------------------------------------------------------------------------


class TestRemoteNode:
    """RemoteNode dataclass contract."""

    def test_endpoint_field_stored(self):
        node = RemoteNode(node_id="n1", endpoint="http://1.2.3.4:8080")
        assert node.endpoint == "http://1.2.3.4:8080"

    def test_online_defaults_true(self):
        node = RemoteNode(node_id="n1", endpoint="http://x:8080")
        assert node.online is True

    def test_latency_defaults_50ms(self):
        node = RemoteNode(node_id="n1", endpoint="http://x:8080")
        assert node.latency_ms == pytest.approx(50.0)


# ---------------------------------------------------------------------------
# RoutingDecision
# ---------------------------------------------------------------------------


class TestRoutingDecision:
    """RoutingDecision dataclass contract."""

    def test_local_decision_fields(self):
        decision = RoutingDecision(
            local=True,
            target_node=None,
            reason="local_preferred",
            estimated_latency_ms=0.0,
        )
        assert decision.local is True
        assert decision.target_node is None
        assert decision.reason == "local_preferred"

    def test_remote_decision_fields(self):
        node = RemoteNode(node_id="n1", endpoint="http://x:8080")
        decision = RoutingDecision(
            local=False,
            target_node=node,
            reason="remote_capable",
            estimated_latency_ms=42.0,
        )
        assert decision.local is False
        assert decision.target_node.node_id == "n1"
        assert decision.estimated_latency_ms == pytest.approx(42.0)


# ---------------------------------------------------------------------------
# _CircuitBreaker
# ---------------------------------------------------------------------------


class TestCircuitBreaker:
    """_CircuitBreaker state machine contract."""

    def test_new_breaker_allows_execution(self):
        cb = _CircuitBreaker()
        assert cb.can_execute() is True

    def test_failures_below_threshold_dont_open(self):
        cb = _CircuitBreaker()
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD - 1):
            cb.record_failure()
        assert cb.can_execute() is True

    def test_threshold_failures_open_breaker(self):
        cb = _CircuitBreaker()
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
            cb.record_failure()
        assert cb.can_execute() is False

    def test_success_resets_failure_count(self):
        cb = _CircuitBreaker()
        for _ in range(3):
            cb.record_failure()
        cb.record_success()
        assert cb.failure_count == 0

    def test_success_closes_open_breaker(self):
        cb = _CircuitBreaker()
        for _ in range(_CircuitBreaker.FAILURE_THRESHOLD):
            cb.record_failure()
        cb.record_success()
        assert cb.can_execute() is True

    def test_failure_threshold_constant_is_five(self):
        assert _CircuitBreaker.FAILURE_THRESHOLD == 5

    def test_open_duration_constant_is_30s(self):
        assert _CircuitBreaker.OPEN_DURATION_S == 30.0


# ---------------------------------------------------------------------------
# ClusterRegistry
# ---------------------------------------------------------------------------


class TestClusterRegistry:
    """ClusterRegistry in-memory node lifecycle contract."""

    def test_register_adds_node(self):
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("n1", {"ip": "1.1.1.1", "port": 8080})
        assert reg.get_node("n1") is not None

    def test_get_returns_none_for_missing_node(self):
        reg = ClusterRegistry(node_ttl=60.0)
        assert reg.get_node("ghost") is None

    def test_deregister_removes_node(self):
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("n1", {})
        reg.deregister("n1")
        assert reg.get_node("n1") is None

    def test_get_alive_nodes_excludes_expired(self):
        """Nodes past their TTL are not returned by get_alive_nodes."""
        reg = ClusterRegistry(node_ttl=0.01)
        reg.register("n1", {"ip": "1.1.1.1"})
        time.sleep(0.05)
        alive = reg.get_alive_nodes()
        assert not any(n.get("registered_at", 0) for n in alive if False), "just structural"
        # expired node should not be present
        assert all(time.time() - n.get("registered_at", 0) < reg.node_ttl for n in alive)

    def test_heartbeat_refreshes_registration(self):
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("n1", {"ip": "1.1.1.1"})
        old_ts = reg.get_node("n1")["registered_at"]
        time.sleep(0.01)
        reg.heartbeat("n1")
        new_ts = reg.get_node("n1")["registered_at"]
        assert new_ts >= old_ts

    def test_size_counts_alive_nodes(self):
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("a", {})
        reg.register("b", {})
        assert reg.size() == 2

    def test_get_alive_returns_copy(self):
        """get_alive_nodes returns dicts that are copies (not live references)."""
        reg = ClusterRegistry(node_ttl=60.0)
        reg.register("n1", {"ip": "1.1.1.1"})
        nodes = reg.get_alive_nodes()
        nodes[0]["ip"] = "MUTATED"
        # Original should be unchanged
        assert reg.get_node("n1")["ip"] == "1.1.1.1"


# ---------------------------------------------------------------------------
# ParsedBOSURI
# ---------------------------------------------------------------------------


class TestParsedBOSURI:
    """ParsedBOSURI parsing correctness."""

    def test_two_segment_uri(self):
        uri = parse_bos_uri("bos://domain/resource")
        assert uri.domain == "domain"
        assert uri.resource == "resource"
        assert uri.action == "default"
        assert uri.node_id is None

    def test_three_segment_uri(self):
        uri = parse_bos_uri("bos://domain/resource/action")
        assert uri.domain == "domain"
        assert uri.resource == "resource"
        assert uri.action == "action"

    def test_raw_field_preserved(self):
        raw = "bos://domain/resource/action"
        uri = parse_bos_uri(raw)
        assert uri.raw == raw

    def test_invalid_scheme_raises_value_error(self):
        with pytest.raises(ValueError):
            parse_bos_uri("https://example.com/a/b")

    def test_single_segment_raises_value_error(self):
        with pytest.raises(ValueError):
            parse_bos_uri("bos://only-one")

    def test_node_id_extracted_from_four_segments(self):
        uri = parse_bos_uri("bos://node-abc-001/domain/resource/action")
        assert uri.node_id == "node-abc-001"
        assert uri.domain == "domain"
        assert uri.resource == "resource"
        assert uri.action == "action"
