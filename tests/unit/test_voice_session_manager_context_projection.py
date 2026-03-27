"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: tests/unit
Summary: "Voice session join-point tests for continuity context projection."
---
"""

from __future__ import annotations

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

    snapshot = get_voice_session_snapshot(manager.session_id)
    listed = list_voice_session_snapshots()

    assert snapshot is not None
    assert snapshot["session_id"] == manager.session_id
    assert snapshot["surface_role"] == "voice"
    assert snapshot["queue_depth"] == 0
    assert any(item["session_id"] == manager.session_id for item in listed)
