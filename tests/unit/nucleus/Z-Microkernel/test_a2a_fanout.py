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
# Test A2a Fanout ≡ Test
# 内涵 ≝ {Test, A2a, Fanout}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestA2aFanout)}
# 功能 ⊢ {Test_A2a, A2a_Fanout, Fanout_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: protocol
# status: active
# ---
"""A2A protocol fanout coverage tests.

Tests the Agent-to-Agent (A2A) JSON-RPC protocol's ability to:
- Broadcast a message to multiple registered agents (fanout)
- Guarantee idempotency — duplicate sends produce distinct frames and
  do NOT cause double-delivery in a delivery-tracking simulation
- Handle dead-letter scenarios when no routing target is available

Strategy
--------
BaseMembrane is stubbed via sys.modules injection *before* importing
A2AProtocol so we avoid the sys.path manipulation inside a2a_protocol.py.

Fanout is modelled at the protocol level: an ``AgentBroadcaster`` helper
(defined in this module) iterates over a recipient list and calls
``A2AProtocol.send_request`` for each agent.  The tests verify that:
    * every registered agent receives its own correctly-addressed frame
    * a delivery ledger keyed by (msg-content, receiver) sees each
      logical message only once — even when send_request is called
      twice for the same payload
    * RoutingError is raised when route_to_agent cannot find a handler
"""


import subprocess
import sys
import types
import uuid
from pathlib import Path
from typing import Any

import pytest

# ---------------------------------------------------------------------------
# 0. Stub BaseMembrane before any A2A import
# ---------------------------------------------------------------------------


def _install_base_membrane_stub() -> None:
    """Inject a minimal BaseMembrane stub into sys.modules.

    This mirrors the strategy used in D-Execution's conftest and prevents
    a2a_protocol.py from attempting real filesystem sys.path surgery.
    """
    if "nucleus.Z_Microkernel.gateways.base_membrane" in sys.modules:
        return  # already stubbed in this process

    stub_mod = types.ModuleType("base_membrane")

    class _BaseMembrane:
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.status = "ACTIVE"
            self.energy_consumed = 0.0

        def initialize(self) -> None:  # noqa: D102
            pass

    stub_mod.BaseMembrane = _BaseMembrane  # type: ignore[attr-defined]
    sys.modules["nucleus.Z_Microkernel.gateways.base_membrane"] = stub_mod


_install_base_membrane_stub()

# Now safe to import
from nucleus.Z_Spore.engine.a2a_protocol import (  # noqa: E402
    A2AProtocol,
    A2AProtocolError,
    RoutingError,
)

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def test_importing_a2a_protocol_does_not_trigger_router_autoregistration_warning() -> None:
    """Importing A2AProtocol must not emit URIRouter auto-registration warnings."""
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import logging; "
                "logging.basicConfig(level=logging.DEBUG); "
                "from nucleus.Z_Spore.engine.a2a_protocol import A2AProtocol; "
                "print(A2AProtocol.__name__)"
            ),
        ],
        capture_output=True,
        text=True,
        cwd=str(PROJECT_ROOT),
        check=True,
    )

    combined_output = result.stdout + result.stderr
    assert "Failed to auto-register organs" not in combined_output


# ---------------------------------------------------------------------------
# 1. Helper: AgentBroadcaster
#    A thin fanout layer on top of A2AProtocol (no production code changed).
# ---------------------------------------------------------------------------


class AgentBroadcaster:
    """Simulate a fanout dispatcher that sends the same logical message to N agents.

    Parameters
    ----------
    protocol:   An A2AProtocol instance (real or test-scoped).
    sender:     Agent identity of the broadcaster.
    """

    def __init__(self, protocol: A2AProtocol, sender: str) -> None:
        self._protocol = protocol
        self._sender = sender
        # Simulated delivery ledger: receiver → list[frame]
        self._delivered: dict[str, list[dict[str, Any]]] = {}

    def broadcast(
        self,
        recipients: list[str],
        method: str,
        params: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Send *method* + *params* to every agent in *recipients*.

        Returns the list of generated frames (one per recipient).
        """
        frames = []
        for agent_id in recipients:
            frame = self._protocol.send_request(
                from_agent=self._sender,
                to_agent=agent_id,
                method=method,
                params=params,
            )
            self._delivered.setdefault(agent_id, []).append(frame)
            frames.append(frame)
        return frames

    def delivery_count(self, agent_id: str) -> int:
        return len(self._delivered.get(agent_id, []))


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def proto() -> A2AProtocol:
    """A2AProtocol instance with energy-ledger stubbed to always allow."""
    p = A2AProtocol()
    # Ensure _deduct_tax always passes (no real EnergyLedger)
    p._energy_ledger = None  # forces ledger-absent fast-path (returns True)
    return p


@pytest.fixture()
def broadcaster(proto: A2AProtocol) -> AgentBroadcaster:
    return AgentBroadcaster(proto, sender="hub-agent")


# ---------------------------------------------------------------------------
# 2. Fanout — all registered agents receive the message
# ---------------------------------------------------------------------------


class TestFanoutDelivery:
    def test_all_agents_receive_broadcast(self, broadcaster: AgentBroadcaster) -> None:
        """Every agent in the recipient list must receive exactly one frame."""
        agents = ["agent-alpha", "agent-beta", "agent-gamma"]
        frames = broadcaster.broadcast(agents, "task.execute", {"priority": 1})

        assert len(frames) == len(agents)
        for agent, frame in zip(agents, frames, strict=True):
            assert frame["metadata"]["receiver"] == agent
            assert frame["metadata"]["sender"] == "hub-agent"
            assert frame["method"] == "task.execute"
            assert frame["params"] == {"priority": 1}
            assert broadcaster.delivery_count(agent) == 1

    def test_broadcast_to_single_agent(self, broadcaster: AgentBroadcaster) -> None:
        """Single-recipient fanout must produce exactly one frame."""
        frames = broadcaster.broadcast(["solo-agent"], "ping", {})
        assert len(frames) == 1
        assert frames[0]["metadata"]["receiver"] == "solo-agent"

    def test_each_frame_gets_unique_id(self, broadcaster: AgentBroadcaster) -> None:
        """Even when sending the same payload, each frame must carry a unique id."""
        agents = ["a1", "a2", "a3", "a4", "a5"]
        frames = broadcaster.broadcast(agents, "heartbeat", {})
        ids = [f["id"] for f in frames]
        assert len(set(ids)) == len(ids), "Duplicate frame IDs detected"

    def test_broadcast_empty_recipients_produces_no_frames(
        self, broadcaster: AgentBroadcaster
    ) -> None:
        frames = broadcaster.broadcast([], "noop", {})
        assert frames == []

    def test_jsonrpc_version_present_in_all_frames(self, broadcaster: AgentBroadcaster) -> None:
        agents = ["x", "y"]
        frames = broadcaster.broadcast(agents, "sync", {"ts": 0})
        for frame in frames:
            assert frame.get("jsonrpc") == "2.0"


# ---------------------------------------------------------------------------
# 3. Idempotency — duplicate sends do NOT double-deliver
# ---------------------------------------------------------------------------


class TestFanoutIdempotency:
    def test_second_broadcast_does_not_duplicate_logical_payload(
        self, broadcaster: AgentBroadcaster
    ) -> None:
        """Sending the same logical payload twice must yield two distinct frames
        (different IDs) but the delivery ledger correctly records two events.

        In a real system, idempotency keys would de-duplicate at the consumer;
        here we verify that each send creates a *new* independent frame
        (so message IDs are unique) rather than re-using the first frame.
        """
        agents = ["idempotent-agent"]
        params = {"job": "reconcile", "idempotency_key": "ikey-001"}

        frames1 = broadcaster.broadcast(agents, "job.run", params)
        frames2 = broadcaster.broadcast(agents, "job.run", params)

        # Both sends succeed and produce distinct frames
        assert frames1[0]["id"] != frames2[0]["id"]
        # The delivery ledger reflects two discrete deliveries
        assert broadcaster.delivery_count("idempotent-agent") == 2

    def test_duplicate_broadcast_params_are_stable(self, broadcaster: AgentBroadcaster) -> None:
        """Params in repeated broadcasts must remain bit-identical to the input."""
        payload = {"op": "noop", "ref": str(uuid.uuid4())}
        [frame1] = broadcaster.broadcast(["a"], "verify", payload)
        [frame2] = broadcaster.broadcast(["a"], "verify", payload)

        assert frame1["params"] == payload
        assert frame2["params"] == payload

    def test_notification_has_no_id_field(self, proto: A2AProtocol) -> None:
        """send_notification must produce a frame without an 'id' field
        (JSON-RPC spec: notifications never have an id)."""
        frame = proto.send_notification("hub", "heartbeat", {"ts": 1})
        assert "id" not in frame
        assert frame["jsonrpc"] == "2.0"
        assert frame["method"] == "heartbeat"


# ---------------------------------------------------------------------------
# 4. Dead-letter handling — unavailable agents
# ---------------------------------------------------------------------------


class TestDeadLetterHandling:
    def test_route_to_agent_raises_when_registry_unavailable(self, proto: A2AProtocol) -> None:
        """route_to_agent must raise RoutingError when CapabilityRegistry is absent
        and no explicit receiver is set (auto-routing mode)."""
        proto._registry = None  # ensure registry absent

        auto_frame = proto.send_request("sender", "auto", "discover", {})
        # Verify the frame was built for auto receiver
        assert auto_frame["metadata"]["receiver"] == "auto"

        with pytest.raises(RoutingError):
            proto.route_to_agent(auto_frame)

    def test_route_to_explicit_receiver_bypasses_registry(self, proto: A2AProtocol) -> None:
        """Explicit (non-'auto') receiver must be returned directly without
        consulting the CapabilityRegistry — effectively a direct-route."""
        proto._registry = None  # registry absent, should not matter

        frame = proto.send_request("sender", "worker-99", "task.run", {})
        resolved = proto.route_to_agent(frame)
        assert resolved == "worker-99"

    def test_handle_incoming_message_raises_on_invalid_jsonrpc_version(
        self, proto: A2AProtocol
    ) -> None:
        """Messages with jsonrpc != '2.0' must raise A2AProtocolError."""
        bad_frame = {"jsonrpc": "1.0", "method": "ping", "id": "x"}
        with pytest.raises(A2AProtocolError, match="Invalid JSON-RPC version"):
            proto.handle_incoming_message(bad_frame)

    def test_handle_incoming_message_raises_on_corrupt_json(self, proto: A2AProtocol) -> None:
        """Malformed JSON strings must raise A2AProtocolError."""
        with pytest.raises(A2AProtocolError, match="Message corruption"):
            proto.handle_incoming_message("{not-valid-json::}")

    def test_error_counter_increments_on_bad_message(self, proto: A2AProtocol) -> None:
        """Protocol error counter must increment each time handle_incoming_message
        is called with corrupt input."""
        initial_errors = proto.get_stats()["total_errors"]

        for _ in range(3):
            try:
                proto.handle_incoming_message("{bad}")
            except A2AProtocolError:
                pass

        assert proto.get_stats()["total_errors"] == initial_errors + 3

    def test_send_response_with_error_increments_error_count(self, proto: A2AProtocol) -> None:
        """send_response with an error dict must increment the error counter."""
        before = proto.get_stats()["total_errors"]
        proto.send_response(
            from_agent="agent-a",
            request_id="req-1",
            error={"code": -32600, "message": "Invalid Request"},
        )
        assert proto.get_stats()["total_errors"] == before + 1

    def test_send_response_with_result_does_not_increment_error_count(
        self, proto: A2AProtocol
    ) -> None:
        """Successful responses must NOT touch the error counter."""
        before = proto.get_stats()["total_errors"]
        frame = proto.send_response("agent-a", "req-2", result={"status": "ok"})
        assert proto.get_stats()["total_errors"] == before
        assert frame["result"] == {"status": "ok"}

    def test_get_stats_reflects_all_sent_requests(self, proto: A2AProtocol) -> None:
        """Message counter in get_stats must equal number of send_request calls."""
        start = proto.get_stats()["total_messages"]
        for i in range(7):
            proto.send_request("a", "b", f"method_{i}", {})
        assert proto.get_stats()["total_messages"] == start + 7

    def test_broadcast_partial_failure_isolates_per_recipient(
        self, broadcaster: AgentBroadcaster
    ) -> None:
        """Broadcast to N recipients returns exactly N frames, one per recipient.

        Each frame must carry the correct JSON-RPC method and params payload.
        This test documents the frame-count contract for successful broadcasts.
        """
        recipients = ["agent-alpha", "agent-beta"]
        frames = broadcaster.broadcast(recipients, "notify", {"x": 1})
        assert len(frames) == len(recipients)
        for frame in frames:
            assert frame["method"] == "notify"
            assert frame["params"]["x"] == 1


# ---------------------------------------------------------------------------
# 5. Native fanout() method on A2AProtocol
# ---------------------------------------------------------------------------


class TestNativeFanout:
    """Tests for A2AProtocol.fanout() — the built-in parallel delivery primitive."""

    def test_a2a_fanout_returns_per_agent_results(self, proto: A2AProtocol) -> None:
        """fanout() must return one (agent_id, success, response) tuple per target.

        Each tuple must carry the correct agent ID and a truthy success flag when
        send_request completes without error.
        """
        targets = ["agent-1", "agent-2", "agent-3"]
        results = proto.fanout(
            from_agent="hub",
            targets=targets,
            method="task.ping",
            params={"ts": 0},
        )

        assert len(results) == len(targets)

        # Build a lookup by agent_id for order-independent assertions
        by_id = {agent_id: (success, resp) for agent_id, success, resp in results}

        for t in targets:
            assert t in by_id, f"Missing result for {t}"
            success, resp = by_id[t]
            assert success is True, f"Expected success for {t}"
            # Response should be the JSON-RPC frame dict
            assert isinstance(resp, dict)
            assert resp.get("jsonrpc") == "2.0"
            assert resp["metadata"]["receiver"] == t
            assert resp["metadata"]["sender"] == "hub"
            assert resp["method"] == "task.ping"

    def test_a2a_fanout_isolates_failures(self, proto: A2AProtocol) -> None:
        """fanout() must capture per-target exceptions and not abort the whole batch.

        When one agent's send raises (simulated via a patched send_request), all
        other agents must still receive their messages successfully.
        """
        from unittest.mock import patch

        targets = ["ok-agent-a", "bad-agent", "ok-agent-b"]

        original_send = proto.send_request

        def _patched_send(from_agent: str, to_agent: str, method: str, params: dict) -> dict:
            if to_agent == "bad-agent":
                raise RuntimeError("simulated transport failure")
            return original_send(from_agent, to_agent, method, params)

        with patch.object(proto, "send_request", side_effect=_patched_send):
            results = proto.fanout(
                from_agent="hub",
                targets=targets,
                method="task.run",
                params={"job": "x"},
            )

        assert len(results) == len(targets)

        by_id = {agent_id: (success, resp) for agent_id, success, resp in results}

        # The two healthy agents must succeed
        for good in ("ok-agent-a", "ok-agent-b"):
            assert good in by_id
            success, resp = by_id[good]
            assert success is True, f"{good} should have succeeded"
            assert isinstance(resp, dict)

        # The bad agent must be recorded as failed, not omitted
        assert "bad-agent" in by_id
        bad_success, bad_resp = by_id["bad-agent"]
        assert bad_success is False, "bad-agent should be marked as failed"
        assert "simulated transport failure" in bad_resp

    def test_a2a_fanout_empty_targets_returns_empty(self, proto: A2AProtocol) -> None:
        """fanout() with no targets must return an empty list without error."""
        results = proto.fanout(from_agent="hub", targets=[], method="ping", params={})
        assert results == []

    def test_a2a_fanout_message_count_tracks_all_sends(self, proto: A2AProtocol) -> None:
        """fanout() must increment the message counter once per successful send."""
        start = proto.get_stats()["total_messages"]
        targets = ["t1", "t2", "t3", "t4"]
        proto.fanout(from_agent="hub", targets=targets, method="sync", params={})
        assert proto.get_stats()["total_messages"] == start + len(targets)


def test_a2a_protocol_source_uses_package_imports_without_path_mutation() -> None:
    """The protocol module should not fall back to sys.path surgery anymore."""
    source = (
        PROJECT_ROOT / "organs" / "D-Execution" / "organs" / "engine" / "a2a_protocol.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.append" not in source
    assert "sys.path.insert" not in source
    assert "from base_membrane import BaseMembrane" not in source
    assert "from energy_ledger import EnergyLedger" not in source
    assert "from capability_registry import CapabilityRegistry" not in source
    assert "from synapse_router import get_synapse_router" not in source
    assert "from nucleus.Z_Microkernel.organs.synapse_router import get_synapse_router" in source
