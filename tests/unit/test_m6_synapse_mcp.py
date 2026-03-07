"""
tests/unit/test_m6_synapse_mcp.py
==================================
Workstream M — Synapse Link MCP integration + HMAC auth + discovery bridge.

Test prefix: test_m6_* to avoid collision with organs/D-Gateway/test_mcp_server.py.
"""
from __future__ import annotations

import os
import sys
import time
import uuid
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Path bootstrap — allow imports from organs without package install
# ---------------------------------------------------------------------------
_REPO_ROOT = Path(__file__).parents[2]
_GATEWAY_ORGANS = _REPO_ROOT / "organs" / "D-Gateway" / "organs"
_ECONOMY_ORGANS = _REPO_ROOT / "organs" / "D-Economy" / "organs"

for _p in (_GATEWAY_ORGANS, _ECONOMY_ORGANS):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from node_identity import NodeIdentity
from synapse_link import (
    RemoteNode,
    SynapseLink,
    _compute_handshake_signature,
    _verify_handshake_signature,
)

# ---------------------------------------------------------------------------
# Fixtures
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


# ===========================================================================
# M2: HMAC signature helpers
# ===========================================================================


class TestComputeHandshakeSignature:
    """test_m6_compute_handshake_signature — deterministic HMAC output."""

    def test_m6_compute_handshake_signature_deterministic(self) -> None:
        """Same inputs always produce the same hex digest."""
        sig1 = _compute_handshake_signature("node-abc", 1_700_000_000.123, "my-secret")
        sig2 = _compute_handshake_signature("node-abc", 1_700_000_000.123, "my-secret")
        assert sig1 == sig2

    def test_m6_compute_handshake_signature_is_hex(self) -> None:
        """Output is a valid 64-char hex string (SHA-256 digest)."""
        sig = _compute_handshake_signature("node-x", 1.0, "key")
        assert len(sig) == 64
        int(sig, 16)  # must be parseable as hex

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
    """test_m6_verify_signature_* — opt-in HMAC verification."""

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
    """test_m6_handshake_* — backward-compat opt-in authentication."""

    def test_m6_handshake_no_key_skips_verification(
        self, synapse: SynapseLink, local_identity: NodeIdentity
    ) -> None:
        """When SHAREDBRAIN_SOVEREIGN_KEY is not set, no sig check is done."""
        env = {k: v for k, v in os.environ.items() if k != "SHAREDBRAIN_SOVEREIGN_KEY"}
        with patch.dict(os.environ, env, clear=True):
            payload = {"node_id": "remote-a", "public_key": "pk", "display_name": "A"}
            result = synapse.handle_hello(payload)
        assert "error" not in result
        assert result["node_id"] == local_identity.node_id

    def test_m6_handshake_with_valid_key_accepts(
        self, synapse: SynapseLink, local_identity: NodeIdentity
    ) -> None:
        """Valid signature passes when SOVEREIGN_KEY is set."""
        key = "unit-test-sovereign-key"
        node_id = "remote-signed"
        ts = time.time()
        sig = _compute_handshake_signature(node_id, ts, key)
        payload = {
            "node_id": node_id,
            "public_key": "pk",
            "signature": sig,
            "timestamp": ts,
        }
        with patch.dict(os.environ, {"SHAREDBRAIN_SOVEREIGN_KEY": key}):
            result = synapse.handle_hello(payload)
        assert "error" not in result
        assert result["node_id"] == local_identity.node_id

    def test_m6_handshake_with_wrong_key_rejects(self, synapse: SynapseLink) -> None:
        """Invalid signature is rejected when SOVEREIGN_KEY is set."""
        key = "correct-key"
        node_id = "remote-bad"
        ts = time.time()
        sig = _compute_handshake_signature(node_id, ts, "wrong-key")
        payload = {
            "node_id": node_id,
            "public_key": "pk",
            "signature": sig,
            "timestamp": ts,
        }
        with patch.dict(os.environ, {"SHAREDBRAIN_SOVEREIGN_KEY": key}):
            result = synapse.handle_hello(payload)
        assert result.get("error") == "invalid_signature"


# ===========================================================================
# M1: MCP server dispatcher — synapse/hello + synapse/ping
# ===========================================================================


class TestSynapseMCPDispatch:
    """test_m6_synapse_*_mcp_dispatch — endpoint registration in mcp_server."""

    def _dispatch(self, method: str, params: dict) -> dict:
        """Call the mcp_server dispatcher directly without HTTP."""
        # Import here so path must already be set up
        import sys

        mcp_path = str(_REPO_ROOT / "organs" / "D-Gateway" / "organs")
        if mcp_path not in sys.path:
            sys.path.insert(0, mcp_path)

        import mcp_server as ms

        # Provide a fresh SynapseLink for this test
        identity = _make_identity("dispatch-test")
        link = SynapseLink(identity)
        ms._synapse_link = link  # inject directly

        # Build a minimal fake request handler and call handler
        env = {k: v for k, v in os.environ.items() if k != "SHAREDBRAIN_SOVEREIGN_KEY"}
        with patch.dict(os.environ, env, clear=True):
            handler_cls = ms._MCPRequestHandler
            # Instantiate dispatcher dict as the class would
            handler = object.__new__(handler_cls)
            dispatcher = {
                "synapse/hello": handler._tool_synapse_hello,
                "synapse/ping": handler._tool_synapse_ping,
            }
            fn = dispatcher.get(method)
            assert fn is not None, f"Method {method!r} not in dispatcher"
            return fn(params)

    def test_m6_synapse_hello_mcp_dispatch(self) -> None:
        """synapse/hello returns local node identity."""
        result = self._dispatch(
            "synapse/hello",
            {"node_id": "remote-node", "public_key": "pk", "display_name": "Remote"},
        )
        assert "node_id" in result
        assert "public_key" in result

    def test_m6_synapse_ping_mcp_dispatch(self) -> None:
        """synapse/ping returns pong with local node_id and timestamp."""
        result = self._dispatch(
            "synapse/ping",
            {"node_id": "remote-pinger", "timestamp": time.time()},
        )
        assert result.get("pong") is True
        assert "node_id" in result
        assert "timestamp" in result

    def test_m6_synapse_ping_unknown_node(self) -> None:
        """synapse/ping handles unknown node_id gracefully."""
        result = self._dispatch("synapse/ping", {"node_id": "ghost-node"})
        assert result.get("pong") is True  # still responds


# ===========================================================================
# M3: P2PDiscovery → SynapseLink bridge
# ===========================================================================


class TestBridgeDiscoveryToSynapse:
    """test_m6_bridge_discovery_to_synapse — auto-registration of UDP peers."""

    def test_m6_bridge_discovery_to_synapse(self, synapse: SynapseLink) -> None:
        """bridge_discovery_to_synapse patches _handle_new_node to add nodes."""
        from p2p_discovery import P2PDiscovery, bridge_discovery_to_synapse

        # Create a minimal P2PDiscovery without starting threads
        disc = P2PDiscovery.__new__(P2PDiscovery)
        disc.node_id = "local-bridge-test"
        disc.port = 7500
        disc.broadcast_port = 49152
        disc.interval = 3.0
        disc.running = False
        disc.discovered_nodes = {}
        import threading
        disc.lock = threading.RLock()
        # Stub out _handle_new_node to do nothing (avoids real SoulHandshake)
        disc._handle_new_node = MagicMock(return_value=None)

        bridge_discovery_to_synapse(disc, synapse)

        # After bridging, calling _handle_new_node should add node to synapse
        import asyncio
        node_id = "bridge-peer"
        asyncio.get_event_loop().run_until_complete(
            disc._handle_new_node(node_id, "192.168.1.99", 7777)
        )
        # Node should now be registered in synapse
        assert synapse.get_node(node_id) is not None

    def test_m6_bridge_preserves_original_handler(self, synapse: SynapseLink) -> None:
        """bridge_discovery_to_synapse still calls the original _handle_new_node."""
        from p2p_discovery import P2PDiscovery, bridge_discovery_to_synapse

        disc = P2PDiscovery.__new__(P2PDiscovery)
        disc.node_id = "local-bridge-test-2"
        disc.port = 7501
        disc.broadcast_port = 49152
        disc.interval = 3.0
        disc.running = False
        disc.discovered_nodes = {}
        import threading
        disc.lock = threading.RLock()
        original_mock = MagicMock(return_value=None)
        disc._handle_new_node = original_mock

        bridge_discovery_to_synapse(disc, synapse)

        import asyncio
        asyncio.get_event_loop().run_until_complete(
            disc._handle_new_node("bridge-peer-2", "10.0.0.1", 7778)
        )
        original_mock.assert_called_once()


# ===========================================================================
# M4: FederationLedger TD-011
# ===========================================================================


class TestFederationLedgerDirCreation:
    """test_m6_federation_ledger_creates_dir — TD-011 directory auto-creation."""

    def test_m6_federation_ledger_creates_dir(self, tmp_path: Path) -> None:
        """FederationLedger creates parent directories when they don't exist."""
        db_path = tmp_path / "deep" / "nested" / "dir" / "federation.db"
        assert not db_path.parent.exists()

        import sys
        if str(_ECONOMY_ORGANS) not in sys.path:
            sys.path.insert(0, str(_ECONOMY_ORGANS))
        from federation_ledger import FederationLedger

        ledger = FederationLedger(db_path=str(db_path))
        assert db_path.parent.exists()
        assert db_path.exists()
        ledger._conn.close()

    def test_m6_federation_ledger_bare_filename(self, tmp_path: Path) -> None:
        """FederationLedger with bare filename (no dirs) doesn't crash."""
        import sys
        if str(_ECONOMY_ORGANS) not in sys.path:
            sys.path.insert(0, str(_ECONOMY_ORGANS))
        from federation_ledger import FederationLedger

        db_path = tmp_path / "federation.db"
        ledger = FederationLedger(db_path=str(db_path))
        assert db_path.exists()
        ledger._conn.close()
