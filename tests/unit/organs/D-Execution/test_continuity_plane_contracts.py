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
# Test Continuity Plane Contracts ≡ Test
# 内涵 ≝ {Test, Continuity, Plane, Contracts}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestContinuityPlaneContracts)}
# 功能 ⊢ {Test_Continuity, Continuity_Plane, Plane_Init}
# =============================================================================


import pytest

pytest.skip("Session store module not yet implemented (D-Extension Phase 3)", allow_module_level=True)

import json
from datetime import UTC, datetime

from organs.D_Execution.organs.session_store import SessionState, SessionStore
from organs.D_Execution.organs.session_sync import SessionSync
from organs.D_Voice.interfaces.voice_io import VoiceConfig, VoiceResult
from organs.D_Voice.voice_session_manager import VoiceSessionManager


class _CapturingSessionSync:
    def __init__(self) -> None:
        self.saved_state: dict[str, object] | None = None

    def save_session_state(self, state: dict[str, object]) -> dict[str, object]:
        self.saved_state = state
        return {"session_id": str(state["session_id"])}


class _StubStt:
    def transcribe(self, _audio_data: bytes) -> VoiceResult:
        return VoiceResult(
            text="continue session",
            metadata={"device_id": "stt-device", "control_plane": "voice-fallback"},
        )


def test_session_store_persists_explicit_continuity_contract(tmp_path):
    store = SessionStore(storage_dir=str(tmp_path), signature_key=b"continuity-key")
    session = SessionState(
        session_id="sess-1",
        device_id="device-a",
        twin_id="twin-1",
        created_at=datetime.now(UTC).isoformat(),
        last_active=datetime.now(UTC).isoformat(),
        version=0,
        context={"mode": "voice"},
        metadata={"owner_id": "@Prime"},
    )

    result = store.save(session)

    assert result["continuity"]["artifact_type"] == "session_state"
    assert result["continuity"]["scope"] == "session"
    assert result["continuity"]["owner_id"] == "@Prime"
    assert result["continuity"]["integrity"]["checksum"] == result["checksum"]

    raw = json.loads((tmp_path / "session_sess-1.json").read_text(encoding="utf-8"))
    persisted = raw["metadata"]["_continuity"]
    assert persisted["artifact_type"] == "session_state"
    assert persisted["integrity"]["signed"] is True

    restored, error = store.restore("sess-1")

    assert error is None
    assert restored is not None
    assert restored.metadata["_continuity"]["integrity"]["verified"] is True


def test_session_sync_conflict_without_resolver_is_explicitly_degraded(tmp_path):
    sync = SessionSync(registry_path=str(tmp_path / "registry.json"), persist=False)
    sync._conflict_resolver = None

    resolved = sync.resolve_state_conflict(
        session_id="sess-1",
        local_state={"state": "local", "device_id": "device-a", "owner_id": "@Prime"},
        remote_state={"state": "remote", "device_id": "device-b", "owner_id": "@Prime"},
        local_timestamp="2026-03-27T10:00:00+00:00",
        remote_timestamp="2026-03-27T10:05:00+00:00",
    )

    assert resolved["state"] == "remote"
    assert resolved["_continuity"]["artifact_type"] == "session_sync_resolution"
    assert resolved["_continuity"]["status"] == "degraded"
    assert resolved["_continuity"]["requires_review"] is True
    assert resolved["_continuity"]["integrity"]["strategy"] == "no_conflict_resolver"


def test_session_sync_persists_projected_runtime_context_metadata(tmp_path):
    sync = SessionSync(registry_path=str(tmp_path / "registry.json"), persist=True)

    continuity = sync.save_session_state(
        {
            "session_id": "sess-voice",
            "state": "processing",
            "transcript": "continue session",
            "owner_id": "@Prime",
            "controller_session_id": "ctrl-sess-1",
            "controller_node_id": "cockpit-root",
            "control_plane": "cockpit",
            "hive_id": "work-hive",
            "device_id": "device-a",
            "twin_id": "twin-1",
            "source_surface": "voice",
            "continuity_scope": "continuity-plane",
        }
    )

    assert continuity is not None
    assert continuity["truth_owner"] == "D-Execution"
    assert continuity["controller_session_id"] == "ctrl-sess-1"
    assert continuity["controller_node_id"] == "cockpit-root"
    assert continuity["control_plane"] == "cockpit"
    assert continuity["hive_id"] == "work-hive"
    assert continuity["device_id"] == "device-a"
    assert continuity["twin_id"] == "twin-1"
    assert continuity["source_surface"] == "voice"
    assert continuity["scope"] == "continuity-plane"

    raw = json.loads((tmp_path / ".session_sess-voice.json").read_text(encoding="utf-8"))
    assert raw["_continuity"]["truth_owner"] == "D-Execution"
    assert raw["_continuity"]["controller_session_id"] == "ctrl-sess-1"


def test_voice_session_manager_enriches_execution_continuity_payload():
    manager = VoiceSessionManager(
        stt_provider=_StubStt(),
        config=VoiceConfig(
            provider_type="stub",
            metadata={
                "owner_id": "@Prime",
                "device_id": "device-a",
                "twin_id": "twin-1",
                "controller_session_id": "ctrl-sess-1",
                "controller_node_id": "cockpit-root",
                "control_plane": "cockpit",
                "hive_id": "work-hive",
                "continuity_scope": "continuity-plane",
            },
        ),
    )
    capturing_sync = _CapturingSessionSync()
    manager._session_sync = capturing_sync

    manager._process_audio([b"audio"])

    assert capturing_sync.saved_state is not None
    saved = capturing_sync.saved_state
    assert saved["session_id"] == manager.session_id
    assert saved["owner_id"] == "@Prime"
    assert saved["device_id"] == "device-a"
    assert saved["twin_id"] == "twin-1"
    assert saved["controller_session_id"] == "ctrl-sess-1"
    assert saved["controller_node_id"] == "cockpit-root"
    assert saved["control_plane"] == "cockpit"
    assert saved["hive_id"] == "work-hive"
    assert saved["continuity_scope"] == "continuity-plane"
    assert saved["source_surface"] == "voice"
    assert saved["continuity_context"]["controller_session_id"] == "ctrl-sess-1"
