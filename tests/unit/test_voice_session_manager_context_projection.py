from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: tests/unit
Summary: "Voice session join-point tests for continuity context projection."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Voice Session Manager Context Projection ≡ Test
# 内涵 ≝ {Test, Voice, Session, Manager, Context, Projection}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVoiceSessionManagerContextProjection)}
# 功能 ⊢ {Test_Voice, Voice_Session, Session_Init}
# =============================================================================



from types import SimpleNamespace
from unittest.mock import patch

import pytest

from organs.D_Execution.organs.engine.result_bus import ResultBus
from organs.D_Voice.interfaces.voice_io import VoiceConfig, VoiceResult
from organs.D_Voice.voice_session_manager import (
    VoiceSessionManager,
    get_voice_session_snapshot,
    list_voice_session_snapshots,
)


class _FakeSTT:
    def transcribe(self, audio_data: bytes) -> VoiceResult:
        assert audio_data == b"audio"
        return VoiceResult(
            text="help",
            confidence=0.9,
            metadata={
                "device_id": "device-b",
                "twin_id": "twin-b",
                "controller_session_id": "sess-join",
                "controller_node_id": "node-join",
                "control_plane": "cockpit",
                "hive_id": "hive-join",
                "source": "headset",
            },
        )


class _RecordingDigestor:
    def __init__(self) -> None:
        self.last_context: dict[str, object] | None = None

    def ingest(self, text: str, context: dict[str, object] | None = None) -> object:
        self.last_context = dict(context or {})

        class _Stage:
            value = "ingested"

        class _Particle:
            id = "VOICE-PARTICLE-JOIN"
            intent = text
            stage = _Stage()

        return _Particle()


class _RecordingSessionSync:
    def __init__(self) -> None:
        self.saved_state: dict[str, object] | None = None

    def save_session_state(self, state: dict[str, object]) -> dict[str, object]:
        self.saved_state = dict(state)
        return dict(state)


def test_voice_session_manager_merges_runtime_metadata_into_continuity_context() -> None:
    """Join-point projection should carry runtime metadata into digest and sync."""

    digestor = _RecordingDigestor()
    sync = _RecordingSessionSync()
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        tts_provider=None,
        intent_digestor=digestor,
        config=VoiceConfig(
            provider_type="voice-session",
            metadata={
                "owner_id": "@Prime",
                "governance_scope": "cockpit",
                "sovereignty_level": "root-delegated",
                "risk_tier": "high",
            },
        ),
    )
    manager._session_sync = sync

    manager._process_audio([b"audio"])

    assert digestor.last_context is not None
    assert digestor.last_context["session_id"] == manager.session_id
    assert digestor.last_context["controller_session_id"] == "sess-join"
    assert digestor.last_context["controller_node_id"] == "node-join"
    assert digestor.last_context["control_plane"] == "cockpit"
    assert digestor.last_context["device_id"] == "device-b"
    assert digestor.last_context["twin_id"] == "twin-b"
    assert digestor.last_context["hive_id"] == "hive-join"
    assert digestor.last_context["source"] == "headset"

    assert sync.saved_state is not None
    assert sync.saved_state["session_id"] == manager.session_id
    assert sync.saved_state["source_surface"] == "voice"
    assert sync.saved_state["particle_id"] == "VOICE-PARTICLE-JOIN"
    assert sync.saved_state["device_id"] == "device-b"
    assert sync.saved_state["twin_id"] == "twin-b"
    assert sync.saved_state["controller_session_id"] == "sess-join"
    assert sync.saved_state["controller_node_id"] == "node-join"
    assert sync.saved_state["control_plane"] == "cockpit"
    assert sync.saved_state["hive_id"] == "hive-join"

    continuity_context = sync.saved_state["continuity_context"]
    assert isinstance(continuity_context, dict)
    assert continuity_context["session_id"] == manager.session_id
    assert continuity_context["owner_id"] == "@Prime"
    assert continuity_context["device_id"] == "device-b"
    assert continuity_context["twin_id"] == "twin-b"


def test_voice_session_manager_registers_read_only_snapshot_helpers() -> None:
    """Voice session observability helpers should surface the live session without claiming truth."""
    manager = VoiceSessionManager(
        stt_provider=None,
        tts_provider=None,
        intent_digestor=None,
        config=VoiceConfig(provider_type="voice-session"),
    )
    try:
        snapshot = get_voice_session_snapshot(manager.session_id)
        listed = list_voice_session_snapshots()

        assert snapshot is not None
        assert snapshot["session_id"] == manager.session_id
        assert snapshot["surface_role"] == "voice"
        assert snapshot["queue_depth"] == 0
        assert any(item["session_id"] == manager.session_id for item in listed)
    finally:
        manager.unregister_session()


def test_voice_session_snapshot_exposes_continuity_summary_and_last_particle() -> None:
    digestor = _RecordingDigestor()
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        tts_provider=None,
        intent_digestor=digestor,
        config=VoiceConfig(
            provider_type="voice-session",
            metadata={
                "owner_id": "@Prime",
                "governance_scope": "cockpit",
                "sovereignty_level": "root-delegated",
                "risk_tier": "high",
            },
        ),
    )

    try:
        manager._process_audio([b"audio"])
        snapshot = get_voice_session_snapshot(manager.session_id)

        assert snapshot is not None
        assert snapshot["last_particle_id"] == "VOICE-PARTICLE-JOIN"
        assert snapshot["last_intent_stage"] == "ingested"
        assert snapshot["continuity_context"] == {
            "session_id": manager.session_id,
            "controller_session_id": "sess-join",
            "controller_node_id": "node-join",
            "control_plane": "cockpit",
            "owner_id": "@Prime",
            "hive_id": "hive-join",
            "device_id": "device-b",
            "twin_id": "twin-b",
            "source": "headset",
            "scope": "",
            "continuity_scope": "",
        }
    finally:
        manager.unregister_session()


def test_voice_session_reset_cleans_result_bus_subscriptions() -> None:
    """Voice session cleanup should release task-scoped ResultBus subscriptions."""
    from organs.D_Execution.organs.engine.result_bus import ResultBus

    ResultBus.reset_instance()
    try:
        manager = VoiceSessionManager(
            stt_provider=None,
            tts_provider=None,
            intent_digestor=None,
            config=VoiceConfig(provider_type="voice-session"),
        )
        bus = ResultBus.get_instance()

        manager._subscribe_result_bus("task-a", "worker-a")
        manager._subscribe_result_bus("task-b", "worker-a")

        assert bus.subscription_count("worker-a") == 2
        assert manager.get_session_info()["result_subscription_count"] == 2

        assert manager._unsubscribe_result_bus("task-a", "worker-a") is True
        assert bus.subscription_count("worker-a") == 1

        manager.reset()

        assert bus.subscription_count("worker-a") == 0
        assert manager.get_session_info()["result_subscription_count"] == 0
    finally:
        ResultBus.reset_instance()


def test_voice_session_manager_cleans_task_scoped_result_bus_subscription_only() -> None:
    ResultBus.reset_instance()
    bus = ResultBus.get_instance()
    manager = VoiceSessionManager(
        stt_provider=None,
        tts_provider=None,
        intent_digestor=None,
        config=VoiceConfig(provider_type="voice-session"),
    )

    try:
        with (
            patch.object(bus, "_persist_result", return_value=None),
            patch.object(manager, "converge_result_bus_outcome") as converge,
        ):
            manager._subscribe_result_bus("task-a", "worker-1")
            manager._subscribe_result_bus("task-b", "worker-1")

            assert manager.get_session_info()["result_subscription_count"] == 2
            assert bus.subscription_count("worker-1") == 2

            assert manager._unsubscribe_result_bus("task-a", "worker-1") is True
            assert manager.get_session_info()["result_subscription_count"] == 1
            assert bus.subscription_count("worker-1") == 1

            bus.post_result(SimpleNamespace(task_id="task-b", worker_id="worker-1"))

        converge.assert_called_once_with("worker-1", task_id="task-b")
    finally:
        ResultBus.reset_instance()


def test_voice_session_manager_result_bus_callback_isolates_runtime_errors() -> None:
    ResultBus.reset_instance()
    bus = ResultBus.get_instance()
    manager = VoiceSessionManager(
        stt_provider=None,
        tts_provider=None,
        intent_digestor=None,
        config=VoiceConfig(provider_type="voice-session"),
    )

    try:
        with (
            patch.object(bus, "_persist_result", return_value=None),
            patch.object(
                manager,
                "converge_result_bus_outcome",
                side_effect=RuntimeError("dispatcher temporarily unavailable"),
            ),
        ):
            manager._subscribe_result_bus("task-a", "worker-1")
            bus.post_result(SimpleNamespace(task_id="task-a", worker_id="worker-1"))

        assert bus.subscription_count("worker-1") == 1
    finally:
        ResultBus.reset_instance()


def test_voice_session_manager_result_bus_callback_bubbles_programming_errors() -> None:
    ResultBus.reset_instance()
    bus = ResultBus.get_instance()
    manager = VoiceSessionManager(
        stt_provider=None,
        tts_provider=None,
        intent_digestor=None,
        config=VoiceConfig(provider_type="voice-session"),
    )

    try:
        with (
            patch.object(bus, "_persist_result", return_value=None),
            patch.object(
                manager,
                "converge_result_bus_outcome",
                side_effect=TypeError("bad callback wiring"),
            ),
        ):
            manager._subscribe_result_bus("task-a", "worker-1")
            with pytest.raises(TypeError, match="bad callback wiring"):
                bus.post_result(SimpleNamespace(task_id="task-a", worker_id="worker-1"))
    finally:
        ResultBus.reset_instance()
