from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: tests/unit
Summary: "Voice session continuity tests for config-backed context projection."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Voice Session Continuity Join ≡ Test
# 内涵 ≝ {Test, Voice, Session, Continuity, Join}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVoiceSessionContinuityJoin)}
# 功能 ⊢ {Test_Voice, Voice_Session, Session_Init}
# =============================================================================



from types import SimpleNamespace
from unittest.mock import patch

from organs.D_Execution.organs.engine.result_bus import ResultBus
from organs.D_Voice.interfaces.voice_io import VoiceConfig, VoiceResult
from organs.D_Voice.voice_session_manager import SessionState, VoiceSessionManager


class _FakeSTT:
    def transcribe(self, audio_data: bytes) -> VoiceResult:
        assert audio_data == b"audio"
        return VoiceResult(text="help", confidence=0.9)


class _RecordingDigestor:
    def __init__(self) -> None:
        self.last_context: dict[str, object] | None = None

    def ingest(self, text: str, context: dict[str, object] | None = None) -> object:
        self.last_context = dict(context or {})

        class _Stage:
            value = "ingested"

        class _Particle:
            id = "VOICE-PARTICLE"
            intent = text
            stage = _Stage()

        return _Particle()


class _StringStageDigestor:
    def ingest(self, text: str, context: dict[str, object] | None = None) -> object:
        class _Particle:
            id = "VOICE-STRING-STAGE"
            intent = text
            stage = "ingested"

        return _Particle()


class _RecordingSessionSync:
    def __init__(self) -> None:
        self.saved_state: dict[str, object] | None = None

    def save_session_state(self, state: dict[str, object]) -> dict[str, object]:
        self.saved_state = dict(state)
        return dict(state)


class _RecordingTTS:
    def __init__(self) -> None:
        self.synthesized: list[str] = []
        self.streamed: list[bytes] = []

    def synthesize(self, text: str) -> bytes:
        self.synthesized.append(text)
        return text.encode("utf-8")

    def stream_audio(self, audio_data: bytes) -> None:
        self.streamed.append(audio_data)


def test_voice_session_manager_projects_continuity_context_into_digest_and_sync() -> None:
    digestor = _RecordingDigestor()
    sync = _RecordingSessionSync()
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        tts_provider=None,
        intent_digestor=digestor,
        config=VoiceConfig(
            provider_type="voice-session",
            metadata={
                "control_plane": "cockpit",
                "controller_session_id": "sess-cockpit",
                "controller_node_id": "node-cockpit",
                "owner_id": "@Prime",
                "hive_id": "personal-hive",
                "governance_scope": "cockpit",
                "sovereignty_level": "root-delegated",
                "risk_tier": "high",
                "device_id": "device-a",
                "twin_id": "twin-a",
                "source": "microphone",
            },
        ),
    )
    manager._session_sync = sync

    manager._process_audio([b"audio"])

    assert digestor.last_context is not None
    assert digestor.last_context["session_id"] == manager.session_id
    assert digestor.last_context["controller_session_id"] == "sess-cockpit"
    assert digestor.last_context["controller_node_id"] == "node-cockpit"
    assert digestor.last_context["control_plane"] == "cockpit"
    assert digestor.last_context["device_id"] == "device-a"
    assert digestor.last_context["twin_id"] == "twin-a"

    assert sync.saved_state is not None
    assert sync.saved_state["session_id"] == manager.session_id
    assert sync.saved_state["particle_id"] == "VOICE-PARTICLE"
    assert sync.saved_state["controller_session_id"] == "sess-cockpit"
    assert sync.saved_state["control_plane"] == "cockpit"
    assert sync.saved_state["owner_id"] == "@Prime"


def test_voice_session_manager_uses_transcript_as_response_fallback_without_digestor() -> None:
    tts = _RecordingTTS()
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        tts_provider=tts,
        intent_digestor=None,
        config=VoiceConfig(provider_type="voice-session"),
    )

    manager._process_audio([b"audio"])

    assert manager.state is SessionState.IDLE
    assert manager.get_session_info()["state"] == SessionState.IDLE.value
    assert manager.get_session_info()["last_transcript"] == "help"
    assert manager._last_intent is not None
    assert manager._last_intent["raw_text"] == "help"
    assert tts.synthesized == ["help"]
    assert tts.streamed == [b"help"]


def test_voice_session_manager_accepts_digestor_particles_with_string_stage() -> None:
    manager = VoiceSessionManager(
        stt_provider=_FakeSTT(),
        tts_provider=None,
        intent_digestor=_StringStageDigestor(),
        config=VoiceConfig(provider_type="voice-session"),
    )

    manager._process_audio([b"audio"])

    assert manager.state is SessionState.IDLE
    assert manager._last_intent is not None
    assert manager._last_intent["particle_id"] == "VOICE-STRING-STAGE"
    assert manager._last_intent["stage"] == "ingested"
    assert manager._last_intent["particle"].id == "VOICE-STRING-STAGE"


def test_voice_session_manager_reset_releases_result_bus_subscriptions() -> None:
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
            manager._subscribe_result_bus("task-b", "worker-2")

            assert manager.get_session_info()["result_subscription_count"] == 2
            assert bus.subscription_count() == 2

            manager.reset()

            assert manager.get_session_info()["result_subscription_count"] == 0
            assert bus.subscription_count() == 0

            bus.post_result(SimpleNamespace(task_id="task-a", worker_id="worker-1"))
            bus.post_result(SimpleNamespace(task_id="task-b", worker_id="worker-2"))

        converge.assert_not_called()
    finally:
        ResultBus.reset_instance()
