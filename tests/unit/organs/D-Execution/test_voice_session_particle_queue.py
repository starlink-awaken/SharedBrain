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
# Test Voice Session Particle Queue ≡ Test
# 内涵 ≝ {Test, Voice, Session, Particle, Queue}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestVoiceSessionParticleQueue)}
# 功能 ⊢ {Test_Voice, Voice_Session, Session_Init}
# =============================================================================


import pytest

pytest.skip("voice_session_particle_queue not yet implemented (D-Extension Phase 3)", allow_module_level=True)

import asyncio
from typing import Any
from unittest.mock import patch

from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge
from nucleus.Z_Spore.interfaces.swarm import TaskResult
from organs.D_Execution.organs.engine.possession_multi_session import (
    PossessionMultiSession,
    SessionPriority,
)
from organs.D_Execution.organs.engine.result_bus import ResultBus
from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState, TaskStore
from organs.D_Execution.organs.intent_particle import IntentParticle
from organs.D_Execution.organs.voice_session_particle_queue import VoiceSessionParticleQueue
from organs.D_Execution.organs.worker_dispatcher import WorkerDispatcher
from organs.D_Voice.interfaces.voice_io import VoiceConfig, VoiceResult
from organs.D_Voice.voice_session_manager import VoiceSessionManager


def _particle(intent: str, capability: str = "voice.help") -> IntentParticle:
    return IntentParticle(intent=intent, required_capabilities=[capability])


def test_voice_session_particle_queue_is_fifo_and_session_scoped() -> None:
    queue = VoiceSessionParticleQueue()
    first = _particle("first")
    second = _particle("second")
    other = _particle("other")

    queue.enqueue_particle(session_id="sess-1", particle=first, continuity_context={"device_id": "a"})
    queue.enqueue_particle(session_id="sess-1", particle=second, continuity_context={"device_id": "a"})
    queue.enqueue_particle(session_id="sess-2", particle=other, continuity_context={"device_id": "b"})

    sess_one = queue.peek_particles_for_session("sess-1")
    sess_two = queue.peek_particles_for_session("sess-2")

    assert [entry.particle_id for entry in sess_one] == [first.id, second.id]
    assert [entry.particle_id for entry in sess_two] == [other.id]
    assert set(queue.get_pending_sessions()) == {"sess-1", "sess-2"}


def test_worker_dispatcher_dispatches_and_acknowledges_queued_particles() -> None:
    queue = VoiceSessionParticleQueue()
    first = _particle("first")
    second = _particle("second")
    queue.enqueue_particle(session_id="sess-1", particle=first, continuity_context={"session_id": "sess-1"})
    queue.enqueue_particle(session_id="sess-1", particle=second, continuity_context={"session_id": "sess-1"})

    dispatcher = WorkerDispatcher(store=object(), registry=None, session_particle_queue=queue)
    calls: list[tuple[str, str, str]] = []

    async def _send(
        tid: str,
        summary: str,
        cap: str,
        handoff_context: dict | None = None,  # noqa: ARG001
    ) -> bool:
        calls.append((tid, summary, cap))
        return True

    dispatcher.send_single_task = _send  # type: ignore[method-assign]

    result = asyncio.run(dispatcher.dispatch_queued_particles("sess-1"))

    assert result["dispatched"] == 2
    assert result["failed"] == 0
    assert result["pending"] == 0
    assert [call[0] for call in calls] == [first.id, second.id]
    assert queue.peek_particles_for_session("sess-1") == []


def test_worker_dispatcher_preserves_failed_particles_in_queue() -> None:
    queue = VoiceSessionParticleQueue()
    first = _particle("first")
    second = _particle("second")
    queue.enqueue_particle(session_id="sess-1", particle=first, continuity_context={"session_id": "sess-1"})
    queue.enqueue_particle(session_id="sess-1", particle=second, continuity_context={"session_id": "sess-1"})

    dispatcher = WorkerDispatcher(store=object(), registry=None, session_particle_queue=queue)

    async def _send(
        tid: str,
        summary: str,
        cap: str,
        handoff_context: dict | None = None,  # noqa: ARG001
    ) -> bool:
        return tid == first.id

    dispatcher.send_single_task = _send  # type: ignore[method-assign]

    result = asyncio.run(dispatcher.dispatch_queued_particles("sess-1"))

    assert result["dispatched"] == 1
    assert result["failed"] == 1
    remaining = queue.peek_particles_for_session("sess-1")
    assert [entry.particle_id for entry in remaining] == [second.id]


def test_send_single_task_attaches_handoff_payload_to_message_envelope() -> None:
    store = TaskStore(":memory:")
    dispatcher = WorkerDispatcher(store=store, registry=None)
    captured: dict[str, object] = {}

    def _send(envelope: Any) -> str:
        captured["payload"] = envelope.payload
        captured["target"] = envelope.target
        return "msg-1"

    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(bos_agent_router_bridge, "agent_send_envelope", side_effect=_send),
        ):
            sent = asyncio.run(
                dispatcher.send_single_task(
                    "task-1",
                    "summarize",
                    "voice.help",
                    handoff_context={
                        "session_id": "sess-voice",
                        "source_surface": "voice",
                        "worker_cohort_session_ids": ["worker-a"],
                    },
                )
            )
        record = store.get("task-1")
    finally:
        store.close()

    assert sent is True
    assert record is not None
    assert record.state is TaskState.running
    assert record.task_type == "voice_handoff"
    assert record.role_id == "voice.help"
    assert captured["target"] == "worker-1"
    assert captured["payload"]["handoff"]["session_id"] == "sess-voice"
    assert captured["payload"]["handoff"]["worker_cohort_session_ids"] == ["worker-a"]
    assert captured["payload"]["handoff"]["source_surface"] == "voice"


def test_worker_dispatcher_records_execution_outcome_in_task_store() -> None:
    store = TaskStore(":memory:")
    try:
        store.save(
            TaskRecord(
                task_id="task-1",
                intent="summarize",
                state=TaskState.running,
                role_id="voice.help",
                task_type="voice_handoff",
                worker_id="worker-1",
            )
        )
        dispatcher = WorkerDispatcher(store=store, registry=None)

        outcome = dispatcher.record_execution_outcome(
            "task-1",
            result={"answer": "ok"},
        )

        record = store.get("task-1")
    finally:
        store.close()

    assert record is not None
    assert record.state is TaskState.completed
    assert record.result == '{"answer": "ok"}'
    assert outcome["state"] == "completed"
    assert outcome["worker_id"] == "worker-1"


def test_worker_dispatcher_consumes_task_scoped_result_bus_entries_without_dropping_others() -> None:
    ResultBus.reset_instance()
    store = TaskStore(":memory:")
    try:
        store.save(
            TaskRecord(
                task_id="task-1",
                intent="voice task 1",
                state=TaskState.running,
                task_type="voice_handoff",
                worker_id="worker-1",
            )
        )
        store.save(
            TaskRecord(
                task_id="task-2",
                intent="voice task 2",
                state=TaskState.running,
                task_type="voice_handoff",
                worker_id="worker-1",
            )
        )
        bus = ResultBus.get_instance()
        with patch.object(bus, "_persist_result", return_value=None):
            bus.post_result(TaskResult(task_id="task-1", worker_id="worker-1", success=True, output="ok-1"))
            bus.post_result(TaskResult(task_id="task-2", worker_id="worker-1", success=True, output="ok-2"))
        dispatcher = WorkerDispatcher(store=store, registry=None)

        outcomes = dispatcher.consume_task_results("worker-1", task_id="task-1")
        remaining = bus.drain_results("worker-1")
        task_one = store.get("task-1")
        task_two = store.get("task-2")
    finally:
        store.close()
        ResultBus.reset_instance()

    assert len(outcomes) == 1
    assert outcomes[0]["task_id"] == "task-1"
    assert outcomes[0]["state"] == "completed"
    assert outcomes[0]["bus_result"]["output"] == "ok-1"
    assert len(remaining) == 1
    assert remaining[0].task_id == "task-2"
    assert task_one is not None
    assert task_one.state is TaskState.completed
    assert task_two is not None
    assert task_two.state is TaskState.running


def test_worker_dispatcher_projects_continuity_and_cohort_context() -> None:
    queue = VoiceSessionParticleQueue()
    particle = _particle("first")
    particle.context_snapshot = {"turn_id": "turn-1", "surface": "voice"}
    queue.enqueue_particle(
        session_id="sess-voice",
        particle=particle,
        continuity_context={
            "session_id": "sess-voice",
            "controller_session_id": "sess-cockpit",
            "device_id": "device-a",
        },
    )

    possession = PossessionMultiSession()
    possession.create_session("sess-cockpit", "cockpit", SessionPriority.CRITICAL)
    possession.create_session("worker-a", "assistant")
    possession.create_session("worker-b", "assistant")
    possession.bind_controller_worker("sess-cockpit", "worker-a")
    possession.bind_controller_worker("sess-cockpit", "worker-b")

    dispatcher = WorkerDispatcher(store=object(), registry=None, session_particle_queue=queue)
    handoffs: list[dict[str, object]] = []

    async def _send(
        tid: str,
        summary: str,
        cap: str,
        handoff_context: dict | None = None,
    ) -> bool:
        assert tid == particle.id
        assert summary == "first"
        assert cap == "voice.help"
        handoffs.append(dict(handoff_context or {}))
        return True

    dispatcher.send_single_task = _send  # type: ignore[method-assign]

    result = asyncio.run(
        dispatcher.dispatch_queued_particles(
            "sess-voice", possession_session_manager=possession
        )
    )

    assert result["dispatched"] == 1
    assert result["failed"] == 0
    assert result["cohort_bindings"] == {particle.id: ["worker-a", "worker-b"]}
    assert result["topology_failures"] == {}
    assert handoffs[0]["session_id"] == "sess-voice"
    assert handoffs[0]["continuity_context"]["device_id"] == "device-a"
    assert handoffs[0]["context_snapshot"]["turn_id"] == "turn-1"
    assert handoffs[0]["worker_cohort_size"] == 2
    assert handoffs[0]["worker_cohort_session_ids"] == ["worker-a", "worker-b"]


def test_worker_dispatcher_keeps_particle_pending_on_topology_failure() -> None:
    queue = VoiceSessionParticleQueue()
    particle = _particle("first")
    queue.enqueue_particle(
        session_id="sess-voice",
        particle=particle,
        continuity_context={"controller_session_id": "sess-cockpit"},
    )
    dispatcher = WorkerDispatcher(store=object(), registry=None, session_particle_queue=queue)
    possession = PossessionMultiSession()
    calls: list[str] = []

    async def _send(
        tid: str,
        summary: str,
        cap: str,
        handoff_context: dict | None = None,  # noqa: ARG001
    ) -> bool:
        calls.append(tid)
        return True

    dispatcher.send_single_task = _send  # type: ignore[method-assign]

    result = asyncio.run(
        dispatcher.dispatch_queued_particles(
            "sess-voice", possession_session_manager=possession
        )
    )

    assert calls == []
    assert result["dispatched"] == 0
    assert result["failed"] == 1
    assert result["pending"] == 1
    assert result["failed_ids"] == [particle.id]
    assert "sess-cockpit" in result["topology_failures"][particle.id]
    remaining = queue.peek_particles_for_session("sess-voice")
    assert [entry.particle_id for entry in remaining] == [particle.id]


class _FakeSTT:
    def transcribe(self, audio_data: bytes) -> VoiceResult:
        assert audio_data == b"audio"
        return VoiceResult(text="help", confidence=0.9)


class _RecordingDigestor:
    def ingest(self, text: str, context: dict | None = None) -> object:  # noqa: ANN401
        class _Stage:
            value = "ingested"

        particle = IntentParticle(intent=text, required_capabilities=["voice.help"])
        particle.context_snapshot = dict(context or {})

        class _ParticleWrapper(IntentParticle):
            pass

        wrapper = _ParticleWrapper(**particle.to_dict())
        wrapper.stage = _Stage()
        return wrapper


class _RecordingQueue:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def enqueue_particle(self, *, session_id: str, particle: IntentParticle, continuity_context: dict, source_surface: str = "voice") -> object:
        self.calls.append(
            {
                "session_id": session_id,
                "particle_id": particle.id,
                "continuity_context": dict(continuity_context),
                "source_surface": source_surface,
            }
        )

        class _Entry:
            source_surface = source_surface

        return _Entry()

    def size(self, session_id: str) -> int:  # noqa: ARG002
        return len(self.calls)


class _RecordingSessionSync:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []
        self.saved_state: dict[str, object] | None = None

    def save_session_state(self, state: dict[str, object]) -> dict[str, object]:
        self.saved_state = dict(state)
        self.calls.append(dict(state))
        return dict(state)


def test_voice_session_manager_enqueues_particle_for_execution_handoff() -> None:
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(
            provider_type="voice-session",
            metadata={
                "controller_session_id": "sess-cockpit",
                "controller_node_id": "node-cockpit",
                "control_plane": "cockpit",
                "device_id": "device-a",
                "twin_id": "twin-a",
            },
        ),
    )
    queue = _RecordingQueue()
    manager._particle_queue = queue
    manager._session_sync = None

    manager._process_audio([b"audio"])

    assert len(queue.calls) == 1
    call = queue.calls[0]
    assert call["session_id"] == manager.session_id
    assert call["source_surface"] == "voice"
    continuity_context = call["continuity_context"]
    assert continuity_context["controller_session_id"] == "sess-cockpit"
    assert continuity_context["controller_node_id"] == "node-cockpit"
    assert continuity_context["control_plane"] == "cockpit"
    assert continuity_context["device_id"] == "device-a"


def test_voice_session_manager_live_dispatches_queued_particles_when_configured() -> None:
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(
            provider_type="voice-session",
            metadata={
                "controller_session_id": "sess-cockpit",
                "controller_node_id": "node-cockpit",
                "control_plane": "cockpit",
                "device_id": "device-a",
            },
        ),
    )
    queue = VoiceSessionParticleQueue()
    possession = PossessionMultiSession()
    possession.create_session("sess-cockpit", "cockpit", SessionPriority.CRITICAL)
    possession.create_session("worker-a", "assistant")
    possession.bind_controller_worker("sess-cockpit", "worker-a")
    store = TaskStore(":memory:")
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    captured: dict[str, object] = {}
    manager._particle_queue = queue
    manager._session_sync = None
    manager.configure_execution_handoff(
        dispatcher, possession_session_manager=possession
    )

    def _send(envelope: Any) -> str:
        captured["payload"] = envelope.payload
        return "msg-1"

    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(
                bos_agent_router_bridge,
                "agent_send_envelope",
                side_effect=_send,
            ),
        ):
            manager._process_audio([b"audio"])

        assert manager._last_intent is not None
        particle_id = manager._last_intent["particle_id"]
        record = store.get(particle_id)
        assert record is not None
        assert record.state is TaskState.running
        assert record.task_type == "voice_handoff"
        assert record.role_id == "voice.help"
        assert captured["payload"]["handoff"]["worker_cohort_session_ids"] == ["worker-a"]
        assert manager._last_intent["handoff"]["dispatch_triggered"] is True
        assert manager._last_intent["handoff"]["dispatch_mode"] == "sync"
        assert manager._last_intent["handoff"]["dispatch_result"]["dispatched"] == 1
        assert manager._last_intent["handoff"]["dispatch_result"]["task_workers"] == {
            particle_id: "worker-1"
        }
        assert (
            manager._last_intent["handoff"]["dispatch_result"]["result_subscriptions"][particle_id]["subscribed"]
            is True
        )

        session_info = manager.get_session_info()
        assert session_info["queue_depth"] == 0
        assert session_info["last_handoff"]["dispatched"] == 1
        assert session_info["last_handoff"]["cohort_bindings"] == {particle_id: ["worker-a"]}
    finally:
        store.close()


def test_voice_session_manager_surfaces_live_dispatch_failure_without_dropping_queue() -> None:
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(provider_type="voice-session"),
    )
    queue = VoiceSessionParticleQueue()
    store = TaskStore(":memory:")
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    manager._particle_queue = queue
    manager._session_sync = None
    manager.configure_execution_handoff(dispatcher)
    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(
                bos_agent_router_bridge,
                "agent_send_envelope",
                side_effect=RuntimeError("dispatcher offline"),
            ),
        ):
            manager._process_audio([b"audio"])

        assert manager._last_intent is not None
        particle_id = manager._last_intent["particle_id"]
        record = store.get(particle_id)
        assert record is not None
        assert record.state is TaskState.pending
        assert record.task_type == "voice_handoff"
        assert manager._last_intent["handoff"]["dispatch_result"]["error"] == "dispatcher offline"
        assert manager.get_session_info()["queue_depth"] == 1
        assert manager.get_session_info()["last_handoff"]["pending"] == 1
        remaining = queue.peek_particles_for_session(manager.session_id)
        assert len(remaining) == 1
    finally:
        store.close()


def test_voice_session_manager_converges_execution_outcome_into_observability_and_sync() -> None:
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(
            provider_type="voice-session",
            metadata={
                "controller_session_id": "sess-cockpit",
                "controller_node_id": "node-cockpit",
                "control_plane": "cockpit",
            },
        ),
    )
    queue = VoiceSessionParticleQueue()
    store = TaskStore(":memory:")
    sync = _RecordingSessionSync()
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    manager._particle_queue = queue
    manager._session_sync = sync
    manager.configure_execution_handoff(dispatcher)

    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(bos_agent_router_bridge, "agent_send_envelope", return_value="msg-1"),
        ):
            manager._process_audio([b"audio"])
        assert manager._last_intent is not None
        particle_id = manager._last_intent["particle_id"]

        handoff = manager.converge_execution_outcome(
            particle_id,
            result={"answer": "ok"},
        )
        record = store.get(particle_id)
    finally:
        store.close()

    assert record is not None
    assert record.state is TaskState.completed
    assert record.result == '{"answer": "ok"}'
    assert handoff["execution"]["state"] == "completed"
    assert handoff["task_id"] == particle_id
    assert manager.get_session_info()["last_handoff"]["execution"]["result"] == '{"answer": "ok"}'
    assert sync.saved_state is not None
    assert sync.saved_state["handoff_result"]["execution"]["state"] == "completed"
    assert len(sync.calls) >= 2


def test_voice_session_manager_converges_execution_failure_into_observability_and_sync() -> None:
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(provider_type="voice-session"),
    )
    queue = VoiceSessionParticleQueue()
    store = TaskStore(":memory:")
    sync = _RecordingSessionSync()
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    manager._particle_queue = queue
    manager._session_sync = sync
    manager.configure_execution_handoff(dispatcher)

    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(bos_agent_router_bridge, "agent_send_envelope", return_value="msg-1"),
        ):
            manager._process_audio([b"audio"])
        assert manager._last_intent is not None
        particle_id = manager._last_intent["particle_id"]

        handoff = manager.converge_execution_outcome(
            particle_id,
            error="worker failed",
        )
        record = store.get(particle_id)
    finally:
        store.close()

    assert record is not None
    assert record.state is TaskState.failed
    assert record.error == "worker failed"
    assert handoff["execution"]["state"] == "failed"
    assert manager.get_session_info()["last_handoff"]["execution"]["error"] == "worker failed"
    assert sync.saved_state is not None
    assert sync.saved_state["handoff_result"]["execution"]["state"] == "failed"


def test_voice_session_manager_converges_result_bus_outcome_into_observability_and_sync() -> None:
    ResultBus.reset_instance()
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(provider_type="voice-session"),
    )
    queue = VoiceSessionParticleQueue()
    store = TaskStore(":memory:")
    sync = _RecordingSessionSync()
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    manager._particle_queue = queue
    manager._session_sync = sync
    manager.configure_execution_handoff(dispatcher)

    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(bos_agent_router_bridge, "agent_send_envelope", return_value="msg-1"),
        ):
            manager._process_audio([b"audio"])
        assert manager._last_intent is not None
        particle_id = manager._last_intent["particle_id"]

        ResultBus.reset_instance()
        bus = ResultBus.get_instance()
        with patch.object(bus, "_persist_result", return_value=None):
            bus.post_result(
                TaskResult(
                    task_id=particle_id,
                    worker_id="worker-1",
                    success=True,
                    output="worker-ok",
                    duration_s=1.2,
                    eu_consumed=0.4,
                )
            )
        handoff = manager.converge_result_bus_outcome("worker-1")
        record = store.get(particle_id)
    finally:
        store.close()
        ResultBus.reset_instance()

    assert handoff is not None
    assert record is not None
    assert record.state is TaskState.completed
    assert "worker-ok" in record.result
    assert handoff["execution"]["state"] == "completed"
    assert handoff["execution"]["bus_result"]["duration_s"] == 1.2
    assert manager.get_session_info()["last_handoff"]["execution"]["bus_result"]["output"] == "worker-ok"
    assert sync.saved_state is not None
    assert sync.saved_state["handoff_result"]["execution"]["bus_result"]["eu_consumed"] == 0.4


def test_voice_session_manager_auto_converges_result_bus_callback_after_live_dispatch() -> None:
    ResultBus.reset_instance()
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(provider_type="voice-session"),
    )
    queue = VoiceSessionParticleQueue()
    store = TaskStore(":memory:")
    sync = _RecordingSessionSync()
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    manager._particle_queue = queue
    manager._session_sync = sync
    manager.configure_execution_handoff(dispatcher)

    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(bos_agent_router_bridge, "agent_send_envelope", return_value="msg-1"),
        ):
            manager._process_audio([b"audio"])
        assert manager._last_intent is not None
        particle_id = manager._last_intent["particle_id"]
        bus = ResultBus.get_instance()
        with patch.object(bus, "_persist_result", return_value=None):
            bus.post_result(
                TaskResult(
                    task_id=particle_id,
                    worker_id="worker-1",
                    success=True,
                    output="callback-ok",
                )
            )
        record = store.get(particle_id)
        callbacks_after_result = list(bus._callbacks.get("worker-1", []))
        subscription_count = manager.get_session_info()["result_subscription_count"]
    finally:
        store.close()
        ResultBus.reset_instance()

    assert record is not None
    assert record.state is TaskState.completed
    assert "callback-ok" in record.result
    assert manager.get_session_info()["last_handoff"]["execution"]["bus_result"]["output"] == "callback-ok"
    assert callbacks_after_result == []
    assert subscription_count == 0
    assert sync.saved_state is not None
    assert sync.saved_state["handoff_result"]["execution"]["state"] == "completed"


def test_voice_session_manager_reset_cleans_pending_result_bus_subscriptions() -> None:
    ResultBus.reset_instance()
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        intent_digestor=_RecordingDigestor(),
        config=VoiceConfig(provider_type="voice-session"),
    )
    queue = VoiceSessionParticleQueue()
    store = TaskStore(":memory:")
    dispatcher = WorkerDispatcher(store=store, registry=None, session_particle_queue=queue)
    manager._particle_queue = queue
    manager.configure_execution_handoff(dispatcher)

    try:
        with (
            patch.object(dispatcher, "resolve_target", return_value="worker-1"),
            patch.object(bos_agent_router_bridge, "agent_send_envelope", return_value="msg-1"),
        ):
            manager._process_audio([b"audio"])
        bus = ResultBus.get_instance()
        callbacks_before_reset = list(bus._callbacks.get("worker-1", []))
        subscriptions_before_reset = manager.get_session_info()["result_subscription_count"]

        manager.reset()

        callbacks_after_reset = list(bus._callbacks.get("worker-1", []))
        subscriptions_after_reset = manager.get_session_info()["result_subscription_count"]
    finally:
        store.close()
        ResultBus.reset_instance()

    assert len(callbacks_before_reset) == 1
    assert subscriptions_before_reset == 1
    assert callbacks_after_reset == []
    assert subscriptions_after_reset == 0
