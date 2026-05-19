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
# Test Hive Cross Plane Voice Journey ≡ Test
# 内涵 ≝ {Test, Hive, Cross, Plane, Voice, Journey}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHiveCrossPlaneVoiceJourney)}
# 功能 ⊢ {Test_Hive, Hive_Cross, Cross_Init}
# =============================================================================

# ---
# domain: shared-brain-bos
# layer: integration-test
# status: active
# ---

import asyncio
from typing import Any
from unittest.mock import patch

from fastapi.testclient import TestClient

from bin.bos_web_dashboard import _read_voice_session_snapshots
from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api
from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.decision_state_machine import (
    DecisionStateMachine,
    ProposalState,
)
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from nucleus.Z_Microkernel.syscall.role_policy_gate import RolePolicyDecision
from nucleus.Z_Spore.interfaces.swarm import TaskResult
from organs.D_Execution.organs.engine.result_bus import ResultBus
from organs.D_Execution.organs.engine.task_store import TaskState, TaskStore
from organs.D_Execution.organs.intent_particle import IntentParticle
from organs.D_Execution.organs.voice_session_particle_queue import VoiceSessionParticleQueue
from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher
from organs.D_Governance.organs.uri.uri_registrar import register_governance_routes
from organs.D_Voice.interfaces.voice_io import VoiceConfig, VoiceResult
from organs.D_Voice.voice_session_manager import (
    VoiceSessionManager,
    unregister_voice_session,
)


class _CapturingRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


class _RouterStub:
    last_uri: str | None = None
    last_params: dict[str, Any] | None = None

    @classmethod
    async def call(cls, uri: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        cls.last_uri = uri
        cls.last_params = params
        return {"status": "success", "echo": {"uri": uri, "params": params or {}}}

    @classmethod
    def reset(cls) -> None:
        cls.last_uri = None
        cls.last_params = None


def _make_role_state(role_id: str = "execution-operator") -> dict[str, Any]:
    return {
        "role_id": role_id,
        "binding_strategy": "on_demand",
        "current_worker": "worker-governance",
        "current_task_id": "task-governance",
        "session_id": "sess-cockpit",
        "last_active": "2026-03-16T00:00:00Z",
        "accumulated_load": 0.1,
        "version": 1,
    }


def _make_policy(
    effect: str,
    *,
    role_id: str = "execution-operator",
    resource: str = "bos://execution/task/*",
    action: str = "call",
    required_approval_type: str = "",
) -> dict[str, Any]:
    policy: dict[str, Any] = {
        "role_id": role_id,
        "resource": resource,
        "action": action,
        "effect": effect,
        "reason": f"integration test: {effect}",
    }
    if required_approval_type:
        policy["required_approval_type"] = required_approval_type
    return policy


def _control_plane_envelope(effect: str, **overrides: Any) -> dict[str, Any]:
    envelope: dict[str, Any] = {
        "role_state": _make_role_state(),
        "policies": [_make_policy(effect)],
    }
    if effect == "require_approval":
        envelope["policies"][0]["required_approval_type"] = "operations"
    envelope.update(overrides)
    return envelope


def _fresh_bridge() -> DurableMessageBridge:
    return DurableMessageBridge(EventStore())


def _patch_daemon(monkeypatch: Any, bridge: DurableMessageBridge | None = None) -> None:
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    if bridge is not None:
        monkeypatch.setattr(
            daemon_api,
            "_get_control_plane_bridge",
            lambda: bridge,
        )
    _RouterStub.reset()


class _ProposalSTT:
    def __init__(self, transcript: str) -> None:
        self._transcript = transcript

    def transcribe(self, audio_data: bytes) -> VoiceResult:
        assert audio_data == b"audio"
        return VoiceResult(
            text=self._transcript,
            confidence=0.98,
            metadata={"source": "headset"},
        )


class _JourneyDigestor:
    def __init__(self, *, governance_context: dict[str, object]) -> None:
        self._governance_context = dict(governance_context)

    def ingest(self, text: str, context: dict[str, object] | None = None) -> object:
        particle = IntentParticle(intent=text, required_capabilities=["voice.help"])
        particle.context_snapshot = {
            "governance": dict(self._governance_context),
            "utterance": text,
            "surface_context": dict(context or {}),
        }

        class _Stage:
            value = "ingested"

        class _ParticleWrapper(IntentParticle):
            pass

        wrapper = _ParticleWrapper(**particle.to_dict())
        wrapper.context_snapshot = dict(particle.context_snapshot)
        wrapper.stage = _Stage()
        return wrapper


def _run_hive_handler(handler: object, uri: str, params: dict[str, object]) -> dict[str, Any]:
    return asyncio.run(handler(uri, params))


def test_hive_cross_plane_voice_journey_stages_governance_context_and_projects_read_only_snapshot(
    monkeypatch,
    tmp_path,
) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    ResultBus.reset_instance()

    shared_surface_context = {
        "control_plane": "cockpit",
        "controller_session_id": "sess-cockpit",
        "controller_node_id": "node-cockpit",
        "owner_id": "@Prime",
        "hive_id": "hive-family-alpha",
        "governance_scope": "family.deliberation",
        "sovereignty_level": "root-delegated",
        "risk_tier": "high",
        "device_id": "device-voice",
        "twin_id": "twin-a",
    }

    router = _CapturingRouter()
    register_governance_routes(router)
    deliberate = router.routes["hive"]["deliberate"]

    topic = "Approve the Hive bridge rollout"
    created = _run_hive_handler(
        deliberate,
        "bos://hive/deliberate/create_session",
        {
            "topic": topic,
            "participant_twin_ids": ["twin-a", "twin-b"],
            "consensus_mode": "majority",
        },
    )
    submitted = _run_hive_handler(
        deliberate,
        "bos://hive/deliberate/submit_proposal",
        {
            "session_id": created["session"]["session_id"],
            "twin_id": "twin-a",
            "content": "Approve the Hive bridge rollout for cockpit voice sessions",
        },
    )
    active = _run_hive_handler(deliberate, "bos://hive/deliberate/active", {})

    assert created["status"] == "success"
    assert submitted["status"] == "success"
    assert active["status"] == "success"

    deliberation_session_id = created["session"]["session_id"]
    proposal = submitted["proposal"]
    assert proposal is not None
    assert len(active["sessions"]) == 1
    assert active["sessions"][0]["session_id"] == deliberation_session_id
    assert active["sessions"][0]["proposal_count"] == 1

    bridge = _fresh_bridge()
    _patch_daemon(monkeypatch, bridge)
    client = TestClient(daemon_api.app)
    rpc_response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {
                "intent": "converge_hive_wave",
                "hive_context": {
                    "hive_id": shared_surface_context["hive_id"],
                    "governance_scope": shared_surface_context["governance_scope"],
                    "deliberation_session_id": deliberation_session_id,
                    "deliberation_proposal_id": proposal["proposal_id"],
                },
                "_control_plane": _control_plane_envelope("require_approval"),
            },
        },
    )

    assert rpc_response.status_code == 202
    rpc_payload = rpc_response.json()
    rpc_proposal_id = rpc_payload["proposal_id"]

    staged_proposals = [
        record["payload"]
        for record in bridge.list_outbox(source_id="control-plane:daemon-gate")
        if record["topic"] == "control_plane.proposals"
    ]
    assert len(staged_proposals) == 1
    staged_governance = staged_proposals[0]
    assert staged_governance["proposal_id"] == rpc_proposal_id
    assert staged_governance["payload"]["uri"] == "bos://execution/task/list"
    assert staged_governance["payload"]["params"]["hive_context"] == {
        "hive_id": shared_surface_context["hive_id"],
        "governance_scope": shared_surface_context["governance_scope"],
        "deliberation_session_id": deliberation_session_id,
        "deliberation_proposal_id": proposal["proposal_id"],
    }
    assert staged_governance["payload"]["role_state"]["session_id"] == "sess-cockpit"

    sm = DecisionStateMachine(bridge=bridge)
    gate_decision = RolePolicyDecision(
        allowed=False,
        effect="require_approval",
        reason="integration test: require_approval",
        requires_approval=True,
        approval_type="operations",
    )
    request_context = {
        "work_id": f"gate:{rpc_proposal_id}",
        "uri": "bos://execution/task/list",
        "rpc_proposal_id": rpc_proposal_id,
        "deliberation_session_id": deliberation_session_id,
        "deliberation_proposal_id": proposal["proposal_id"],
        "hive_id": shared_surface_context["hive_id"],
        "governance_scope": shared_surface_context["governance_scope"],
    }
    decision_sm_proposal_id = sm.create_proposal(
        request_context=request_context,
        gate_decision=gate_decision,
    )
    decision_record = sm.submit_decision(
        proposal_id=decision_sm_proposal_id,
        decision="approved",
        approver="ops-lead",
        reason="verified safe for cross-plane anchor",
    )
    decision_sm_proposal = sm.get_proposal(decision_sm_proposal_id)

    assert decision_sm_proposal is not None
    assert decision_sm_proposal["state"] == ProposalState.approved.value
    assert decision_sm_proposal["request_context"] == request_context
    assert decision_record["proposal_id"] == decision_sm_proposal_id
    assert decision_record["outcome"] == "approved"

    queue = VoiceSessionParticleQueue()
    store = TaskStore(":memory:")
    governance_context = {
        "rpc_proposal_id": rpc_proposal_id,
        "decision_sm_proposal_id": decision_sm_proposal_id,
        "deliberation_session_id": deliberation_session_id,
        "deliberation_proposal_id": proposal["proposal_id"],
        "hive_id": shared_surface_context["hive_id"],
        "governance_scope": shared_surface_context["governance_scope"],
        "topic": topic,
    }
    manager = VoiceSessionManager(
        stt_provider=_ProposalSTT(proposal["content"]),
        tts_provider=None,
        intent_digestor=_JourneyDigestor(governance_context=governance_context),
        config=VoiceConfig(
            provider_type="voice-session",
            metadata=dict(shared_surface_context),
        ),
    )
    manager._particle_queue = queue
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    manager.configure_execution_handoff(dispatcher)
    captured_payload: dict[str, Any] = {}
    worker_output = f"{proposal['proposal_id']} converged for {topic}"

    try:
        def _capture_envelope(envelope: Any) -> str:
            captured_payload["payload"] = dict(envelope.payload)
            captured_payload["target"] = envelope.target
            return "msg-1"

        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(
                bos_agent_router_bridge,
                "agent_send_envelope",
                side_effect=_capture_envelope,
            ),
        ):
            manager._process_audio([b"audio"])

        assert manager._last_intent is not None
        particle_id = manager._last_intent["particle_id"]
        assert captured_payload["target"] == "worker-1"
        assert captured_payload["payload"]["handoff"]["source_surface"] == "voice"
        assert captured_payload["payload"]["handoff"]["continuity_context"]["hive_id"] == (
            shared_surface_context["hive_id"]
        )
        assert captured_payload["payload"]["handoff"]["continuity_context"][
            "governance_scope"
        ] == shared_surface_context["governance_scope"]
        assert captured_payload["payload"]["handoff"]["context_snapshot"]["governance"] == (
            governance_context
        )

        ResultBus.get_instance().post_result(
            TaskResult(
                task_id=particle_id,
                worker_id="worker-1",
                success=True,
                output=worker_output,
                duration_s=0.8,
                eu_consumed=0.2,
            )
        )

        record = store.get(particle_id)
        snapshots, error = _read_voice_session_snapshots(manager.session_id)
    finally:
        unregister_voice_session(manager.session_id)
        store.close()
        ResultBus.reset_instance()

    assert record is not None
    assert record.state is TaskState.completed
    assert worker_output in record.result

    assert error is None
    assert len(snapshots) == 1
    snapshot = snapshots[0]
    assert snapshot["session_id"] == manager.session_id
    assert snapshot["surface_role"] == "voice"
    assert snapshot["surface_classification"] == "session_runtime"
    assert snapshot["last_transcript"] == proposal["content"]
    assert snapshot["queue_depth"] == 0
    assert snapshot["result_subscription_count"] == 0
    assert snapshot["surface_context"] == {
        "control_plane": "cockpit",
        "controller_session_id": "sess-cockpit",
        "controller_node_id": "node-cockpit",
        "owner_id": "@Prime",
        "hive_id": "hive-family-alpha",
        "governance_scope": "family.deliberation",
        "sovereignty_level": "root-delegated",
        "risk_tier": "high",
        "device_id": "device-voice",
        "twin_id": "twin-a",
        "continuity_scope": "",
    }
    assert snapshot["last_handoff"]["task_id"] == particle_id
    assert snapshot["last_handoff"]["dispatched"] == 1
    assert snapshot["last_handoff"]["execution"]["state"] == "completed"
    assert snapshot["last_handoff"]["execution"]["worker_id"] == "worker-1"
    assert snapshot["last_handoff"]["execution"]["bus_result"]["output"] == worker_output
    assert snapshot["last_response"] == {
        "status": "completed",
        "text": worker_output,
        "task_id": particle_id,
        "worker_id": "worker-1",
        "source": "worker_result",
    }
