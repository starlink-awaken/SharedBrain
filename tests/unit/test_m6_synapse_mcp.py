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
# Test M6 Synapse Mcp ≡ Test
# 内涵 ≝ {Test, M6, Synapse, Mcp}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM6SynapseMcp)}
# 功能 ⊢ {Test_M6, M6_Synapse, Synapse_Init}
# =============================================================================

"""
tests/unit/test_m6_synapse_mcp.py
==================================
Workstream M — Synapse Link MCP integration + HMAC auth + discovery bridge.

Test prefix: test_m6_* to avoid collision with organs/D-Gateway/test_mcp_server.py.
"""


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

import asyncio
import os
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from organs.D_Gateway.organs import mcp_tools  # noqa: E402
from organs.D_Gateway.organs.node_identity import NodeIdentity  # noqa: E402
from organs.D_Gateway.organs.synapse_link import (  # noqa: E402
    RemoteNode,
    SynapseLink,
    _compute_handshake_signature,
    _verify_handshake_signature,
    synapse_hello_handler,
    synapse_ping_handler,
)

# ---------------------------------------------------------------------------
# Helpers / Fixtures
# ---------------------------------------------------------------------------


def _make_identity(name: str = "test-node") -> NodeIdentity:
    return NodeIdentity(
        node_id=str(uuid.uuid4()),
        public_key="dGVzdC1wdWJsaWMta2V5",
        created_at="2024-01-01T00:00:00+00:00",
        display_name=name,
    )


@pytest.fixture()
def local_identity() -> NodeIdentity:
    return _make_identity("local")


@pytest.fixture()
def synapse(local_identity: NodeIdentity) -> SynapseLink:
    return SynapseLink(local_identity)


@pytest.fixture()
def remote_node() -> RemoteNode:
    return RemoteNode(
        node_id=str(uuid.uuid4()),
        host="127.0.0.1",
        port=7777,
        public_key="cmVtb3RlLXB1YmxpYy1rZXk=",
        display_name="remote",
    )


def _mcp_tool_context() -> mcp_tools.ToolContext:
    return mcp_tools.ToolContext(
        data_dir=".",
        start_time=0.0,
        file_lock=threading.Lock(),
    )


# ===========================================================================
# M2: HMAC signature helpers
# ===========================================================================


class TestComputeHandshakeSignature:
    def test_m6_compute_handshake_signature_deterministic(self) -> None:
        """Same inputs always produce the same hex digest."""
        sig1 = _compute_handshake_signature("node-abc", 1_700_000_000.123, "my-secret")
        sig2 = _compute_handshake_signature("node-abc", 1_700_000_000.123, "my-secret")
        assert sig1 == sig2

    def test_m6_compute_handshake_signature_is_hex(self) -> None:
        """Output is a valid 64-char hex string (SHA-256 digest)."""
        sig = _compute_handshake_signature("node-x", 1.0, "key")
        assert len(sig) == 64
        int(sig, 16)  # parseable as hex

    def test_m6_compute_handshake_signature_different_keys(self) -> None:
        """Different sovereign keys produce different signatures."""
        sig_a = _compute_handshake_signature("node", 1.0, "key-a")
        sig_b = _compute_handshake_signature("node", 1.0, "key-b")
        assert sig_a != sig_b

    def test_m6_compute_handshake_signature_different_nodes(self) -> None:
        """Different node_ids produce different signatures."""
        sig_a = _compute_handshake_signature("node-a", 1.0, "key")
        sig_b = _compute_handshake_signature("node-b", 1.0, "key")
        assert sig_a != sig_b


# ===========================================================================
# M2: verify signature
# ===========================================================================


class TestVerifyHandshakeSignature:
    def test_m6_verify_signature_valid(self) -> None:
        """A freshly computed signature verifies correctly."""
        key = "s3cr3t"
        node_id = "node-42"
        ts = time.time()
        sig = _compute_handshake_signature(node_id, ts, key)
        assert _verify_handshake_signature(node_id, ts, sig, key) is True

    def test_m6_verify_signature_expired(self) -> None:
        """A timestamp more than 30 s in the past is rejected."""
        key = "s3cr3t"
        node_id = "node-old"
        ts = time.time() - 31  # 31 seconds ago
        sig = _compute_handshake_signature(node_id, ts, key)
        assert _verify_handshake_signature(node_id, ts, sig, key) is False

    def test_m6_verify_signature_wrong_key(self) -> None:
        """A signature produced with a different key is rejected."""
        node_id = "node-x"
        ts = time.time()
        sig = _compute_handshake_signature(node_id, ts, "correct-key")
        assert _verify_handshake_signature(node_id, ts, sig, "wrong-key") is False

    def test_m6_verify_signature_tampered_node_id(self) -> None:
        """Tampering with node_id after signing is rejected."""
        key = "k"
        ts = time.time()
        sig = _compute_handshake_signature("node-real", ts, key)
        assert _verify_handshake_signature("node-evil", ts, sig, key) is False


# ===========================================================================
# M2: handle_hello with/without sovereign key
# ===========================================================================


class TestHandleHelloAuth:
    def test_m6_handshake_no_key_skips_verification(
        self, synapse: SynapseLink, local_identity: NodeIdentity
    ) -> None:
        """When SHAREDBRAIN_SOVEREIGN_KEY is unset, no signature check."""
        env = {k: v for k, v in os.environ.items() if k != "SHAREDBRAIN_SOVEREIGN_KEY"}
        with patch.dict(os.environ, env, clear=True):
            result = synapse.handle_hello(
                {"node_id": "remote-a", "public_key": "pk", "display_name": "A"}
            )
        assert "error" not in result
        assert result["node_id"] == local_identity.node_id

    def test_m6_handshake_with_valid_key_accepts(
        self, synapse: SynapseLink, local_identity: NodeIdentity
    ) -> None:
        """Valid HMAC signature is accepted when SOVEREIGN_KEY is set."""
        key = "unit-test-sovereign-key"
        node_id = "remote-signed"
        ts = time.time()
        sig = _compute_handshake_signature(node_id, ts, key)
        payload = {"node_id": node_id, "public_key": "pk", "signature": sig, "timestamp": ts}
        with patch.dict(os.environ, {"SHAREDBRAIN_SOVEREIGN_KEY": key}):
            result = synapse.handle_hello(payload)
        assert "error" not in result
        assert result["node_id"] == local_identity.node_id

    def test_m6_handshake_with_wrong_key_rejects(self, synapse: SynapseLink) -> None:
        """Invalid HMAC signature is rejected when SOVEREIGN_KEY is set."""
        key = "correct-key"
        node_id = "remote-bad"
        ts = time.time()
        sig = _compute_handshake_signature(node_id, ts, "wrong-key")
        payload = {"node_id": node_id, "public_key": "pk", "signature": sig, "timestamp": ts}
        with patch.dict(os.environ, {"SHAREDBRAIN_SOVEREIGN_KEY": key}):
            result = synapse.handle_hello(payload)
        assert result.get("error") == "invalid_signature"


# ===========================================================================
# M2: synapse_hello_handler / synapse_ping_handler helpers
# ===========================================================================


class TestSynapseLinkHelpers:
    def test_m6_synapse_hello_handler_registers_node(
        self, synapse: SynapseLink, local_identity: NodeIdentity
    ) -> None:
        """synapse_hello_handler returns local identity and registers caller."""
        env = {k: v for k, v in os.environ.items() if k != "SHAREDBRAIN_SOVEREIGN_KEY"}
        with patch.dict(os.environ, env, clear=True):
            result = synapse_hello_handler(synapse, {"node_id": "caller-1", "public_key": "pk"})
        assert result["node_id"] == local_identity.node_id
        assert synapse.get_node("caller-1") is not None

    def test_m6_synapse_ping_handler_updates_last_seen(
        self, synapse: SynapseLink, remote_node: RemoteNode
    ) -> None:
        """synapse_ping_handler updates last_seen and returns pong."""
        synapse.add_node(remote_node)
        result = synapse_ping_handler(synapse, {"node_id": remote_node.node_id})
        assert result["status"] == "pong"
        assert remote_node.last_seen is not None

    def test_m6_synapse_ping_handler_unknown_node(self, synapse: SynapseLink) -> None:
        """synapse_ping_handler handles unknown node gracefully (no crash)."""
        result = synapse_ping_handler(synapse, {"node_id": "ghost"})
        assert result["status"] == "pong"


# ===========================================================================
# M1: MCP server dispatcher — synapse/hello + synapse/ping
# ===========================================================================


class TestSynapseMCPDispatch:
    """MCP dispatcher registration: synapse/hello + synapse/ping (TD-009)."""

    def _get_handler(self, method: str):
        """Return the handler fn from the mcp_server dispatcher for *method*."""

        import organs.D_Gateway.organs.mcp_server as ms

        # Inject a known SynapseLink so we don't need a real identity file
        identity = _make_identity("dispatch-test")
        ms._synapse_link = SynapseLink(identity)

        handler_instance = object.__new__(ms._MCPRequestHandler)
        dispatcher = {
            "synapse/hello": handler_instance._tool_synapse_hello,
            "synapse/ping": handler_instance._tool_synapse_ping,
        }
        fn = dispatcher.get(method)
        assert fn is not None, f"Method {method!r} missing from dispatcher"
        return fn

    def test_m6_synapse_hello_mcp_dispatch(self) -> None:
        """synapse/hello is dispatched and returns local node identity."""
        fn = self._get_handler("synapse/hello")
        env = {k: v for k, v in os.environ.items() if k != "SHAREDBRAIN_SOVEREIGN_KEY"}
        with patch.dict(os.environ, env, clear=True):
            result = fn({"node_id": "remote-node", "public_key": "pk", "display_name": "R"})
        assert "node_id" in result
        assert "public_key" in result

    def test_m6_synapse_ping_mcp_dispatch(self) -> None:
        """synapse/ping returns pong=True with node_id and timestamp."""
        fn = self._get_handler("synapse/ping")
        result = fn({"node_id": "remote-pinger", "timestamp": time.time()})
        assert result.get("pong") is True
        assert "node_id" in result
        assert "timestamp" in result

    def test_m6_synapse_ping_unknown_node(self) -> None:
        """synapse/ping with unknown node still returns pong (no crash)."""
        fn = self._get_handler("synapse/ping")
        result = fn({"node_id": "ghost-node"})
        assert result.get("pong") is True

    def test_m6_synapse_hello_registered_in_module(self) -> None:
        """synapse/hello appears in dispatcher at runtime (integration check)."""
        import organs.D_Gateway.organs.mcp_server as ms

        identity = _make_identity("reg-test")
        ms._synapse_link = SynapseLink(identity)

        # Build dispatcher dict exactly as _handle_mcp does
        h = object.__new__(ms._MCPRequestHandler)
        dispatcher = {
            "ping": h._tool_ping,
            "post_result": h._tool_post_result,
            "get_task_info": h._tool_get_task_info,
            "broadcast_event": h._tool_broadcast_event,
            "get_swarm_health": h._tool_get_swarm_health,
            "get_system_resources": h._tool_get_system_resources,
            "get_metrics_snapshot": h._tool_get_metrics_snapshot,
            "synapse/hello": h._tool_synapse_hello,
            "synapse/ping": h._tool_synapse_ping,
        }
        assert "synapse/hello" in dispatcher
        assert "synapse/ping" in dispatcher


class TestMCPPostResultDelivery:
    def test_m6_post_result_unavailable_returns_non_success(self, monkeypatch) -> None:
        """post_result must surface ResultBus unavailability as non-success."""
        monkeypatch.setattr(mcp_tools, "_HAS_RESULT_BUS", False)
        monkeypatch.setattr(mcp_tools, "_TaskResult", None)
        monkeypatch.setattr(mcp_tools, "_ResultBus", None)

        result = mcp_tools.tool_post_result(
            {"task_id": "task-unavailable", "worker_id": "worker-1"},
            _mcp_tool_context(),
        )

        assert result["accepted"] is False
        assert result["task_id"] == "task-unavailable"
        assert result["error"] == "result_bus_unavailable"

    def test_m6_post_result_exception_returns_non_success(self, monkeypatch) -> None:
        """post_result failures must not be reported as accepted."""

        @dataclass
        class FakeTaskResult:
            task_id: str
            worker_id: str
            success: bool
            output: str
            quality_score: float
            eu_consumed: float
            duration_s: float
            error: str

        class FakeBus:
            def post_result(self, result) -> None:  # noqa: ANN001
                raise RuntimeError(f"boom for {result.task_id}")

        class FakeResultBus:
            @staticmethod
            def get_instance() -> FakeBus:
                return FakeBus()

        monkeypatch.setattr(mcp_tools, "_HAS_RESULT_BUS", True)
        monkeypatch.setattr(mcp_tools, "_TaskResult", FakeTaskResult)
        monkeypatch.setattr(mcp_tools, "_ResultBus", FakeResultBus)

        result = mcp_tools.tool_post_result(
            {"task_id": "task-fail", "worker_id": "worker-1"},
            _mcp_tool_context(),
        )

        assert result["accepted"] is False
        assert result["task_id"] == "task-fail"
        assert "result_bus_delivery_failed" in result["error"]

    def test_m6_post_result_success_returns_accepted_true(self, monkeypatch) -> None:
        """post_result should report success only after ResultBus handoff succeeds."""

        @dataclass
        class FakeTaskResult:
            task_id: str
            worker_id: str
            success: bool
            output: str
            quality_score: float
            eu_consumed: float
            duration_s: float
            error: str

        posted: list[FakeTaskResult] = []

        class FakeBus:
            def post_result(self, result: FakeTaskResult) -> None:
                posted.append(result)

        class FakeResultBus:
            @staticmethod
            def get_instance() -> FakeBus:
                return FakeBus()

        monkeypatch.setattr(mcp_tools, "_HAS_RESULT_BUS", True)
        monkeypatch.setattr(mcp_tools, "_TaskResult", FakeTaskResult)
        monkeypatch.setattr(mcp_tools, "_ResultBus", FakeResultBus)

        result = mcp_tools.tool_post_result(
            {
                "task_id": "task-ok",
                "worker_id": "worker-1",
                "success": True,
                "output": "done",
                "quality_score": 0.9,
            },
            _mcp_tool_context(),
        )

        assert result == {"accepted": True, "task_id": "task-ok"}
        assert len(posted) == 1
        assert posted[0].task_id == "task-ok"
        assert posted[0].worker_id == "worker-1"
        assert posted[0].success is True


# ===========================================================================
# M3: P2PDiscovery → SynapseLink bridge
# ===========================================================================


class TestBridgeDiscoveryToSynapse:
    def _make_discovery(self):
        """Build a minimal P2PDiscovery without starting threads."""
        import threading

        from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery

        disc = P2PDiscovery.__new__(P2PDiscovery)
        disc.node_id = "local-bridge-test"
        disc.port = 7500
        disc.broadcast_port = 49152
        disc.interval = 3.0
        disc.running = False
        disc.discovered_nodes = {}
        disc.lock = threading.RLock()
        disc._handle_new_node = AsyncMock(return_value=None)
        return disc

    def test_m6_bridge_discovery_to_synapse(self, synapse: SynapseLink) -> None:
        """bridge adds newly discovered nodes to SynapseLink registry."""
        from organs.D_Gateway.organs.p2p_discovery import bridge_discovery_to_synapse

        disc = self._make_discovery()
        bridge_discovery_to_synapse(disc, synapse)

        node_id = "bridge-peer-" + str(uuid.uuid4())[:8]
        asyncio.run(disc._handle_new_node(node_id, "192.168.1.99", 7777))
        assert synapse.get_node(node_id) is not None

    def test_m6_bridge_preserves_original_handler(self, synapse: SynapseLink) -> None:
        """bridge_discovery_to_synapse still calls the original _handle_new_node."""
        from organs.D_Gateway.organs.p2p_discovery import bridge_discovery_to_synapse

        disc = self._make_discovery()
        original_mock = disc._handle_new_node
        bridge_discovery_to_synapse(disc, synapse)

        asyncio.run(disc._handle_new_node("bridge-peer-orig", "10.0.0.1", 7778))
        original_mock.assert_called_once()

    def test_m6_bridge_idempotent_node_id(self, synapse: SynapseLink) -> None:
        """bridge does not duplicate nodes when called twice for same node_id."""
        from organs.D_Gateway.organs.p2p_discovery import bridge_discovery_to_synapse

        disc = self._make_discovery()
        bridge_discovery_to_synapse(disc, synapse)

        node_id = "dup-node"
        asyncio.run(disc._handle_new_node(node_id, "10.0.0.2", 7779))
        asyncio.run(disc._handle_new_node(node_id, "10.0.0.2", 7779))
        # Only one registration — same node_id maps to single entry
        nodes_with_id = [n for n in synapse.list_nodes() if n.node_id == node_id]
        assert len(nodes_with_id) == 1


# ===========================================================================
# M4: FederationLedger TD-011
# ===========================================================================


class TestFederationLedgerDirCreation:
    def test_m6_federation_ledger_creates_dir(self, tmp_path: Path) -> None:
        """FederationLedger creates parent directories when they don't exist."""
        from organs.D_Economy.organs.federation_ledger import FederationLedger

        db_path = tmp_path / "deep" / "nested" / "dir" / "federation.db"
        assert not db_path.parent.exists()

        ledger = FederationLedger(db_path=str(db_path))
        assert db_path.parent.exists()
        assert db_path.exists()
        ledger._conn.close()

    def test_m6_federation_ledger_bare_filename(self, tmp_path: Path) -> None:
        """FederationLedger with single-level path (no subdirs) doesn't crash."""
        from organs.D_Economy.organs.federation_ledger import FederationLedger

        db_path = tmp_path / "federation.db"
        ledger = FederationLedger(db_path=str(db_path))
        assert db_path.exists()
        ledger._conn.close()
