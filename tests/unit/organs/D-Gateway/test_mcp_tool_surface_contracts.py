from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: tests/unit
Summary: "Focused tests for MCP voice surface boundary contracts."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Mcp Tool Surface Contracts ≡ Test
# 内涵 ≝ {Test, Mcp, Tool, Surface, Contracts}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMcpToolSurfaceContracts)}
# 功能 ⊢ {Test_Mcp, Mcp_Tool, Tool_Init}
# =============================================================================



import threading

from organs.D_Gateway.organs import mcp_tools


def _tool_context() -> mcp_tools.ToolContext:
    return mcp_tools.ToolContext(
        data_dir=".",
        start_time=0.0,
        file_lock=threading.Lock(),
    )


def test_tool_voice_speak_requires_explicit_cockpit_control_plane():
    """Mutating voice output should reject generic MCP ingress."""

    result = mcp_tools.tool_voice_speak({"text": "hello world"}, _tool_context())

    assert result["success"] is False
    assert "cockpit" in result["error"].lower()
    assert result["surface"]["surface_role"] == "mcp"
    assert result["surface"]["ingress_kind"] == "observability"
    assert result["surface"]["canonical_truth"] is False


def test_tool_voice_speak_accepts_explicit_cockpit_surface(monkeypatch):
    """Mutating voice output should allow cockpit-scoped MCP ingress."""

    streamed: list[bytes] = []

    class FakeTTS:
        def synthesize(self, text: str) -> bytes:
            assert text == "hello world"
            return b"audio"

        def stream_audio(self, audio_data: bytes) -> None:
            streamed.append(audio_data)

    class FakeFactory:
        def create(self, provider_type, config):  # noqa: ANN001
            assert provider_type == "elevenlabs"
            assert config.provider_type == "elevenlabs"
            return FakeTTS()

    monkeypatch.setattr(
        "organs.D_Voice.tts.tts_provider.TTSProviderFactory",
        FakeFactory,
    )

    result = mcp_tools.tool_voice_speak(
        {
            "text": "hello world",
            "control_plane": "cockpit",
            "controller_session_id": "sess-cockpit",
            "controller_node_id": "cockpit-node",
            "risk_tier": "high",
        },
        _tool_context(),
    )

    assert result["success"] is True
    assert result["surface"]["surface_role"] == "mcp"
    assert result["surface"]["ingress_kind"] == "sovereign_control"
    assert result["surface"]["control_plane"] == "cockpit"
    assert streamed == [b"audio"]


def test_tool_voice_session_info_returns_observability_surface(monkeypatch):
    """Voice session info should remain an observability surface."""

    class FakeSessionManager:
        def get_session_info(self) -> dict[str, object]:
            return {"state": "idle", "turn_count": 0}

    monkeypatch.setattr(
        "organs.D_Voice.voice_session_manager.VoiceSessionManager",
        FakeSessionManager,
    )

    result = mcp_tools.tool_voice_session_info({"session_id": "sess-observer"}, _tool_context())

    assert result["success"] is True
    assert result["state"] == "idle"
    assert result["surface"]["surface_role"] == "mcp"
    assert result["surface"]["ingress_kind"] == "observability"
    assert result["surface"]["canonical_truth"] is False


def test_tool_voice_intent_digest_returns_perception_surface(monkeypatch):
    """Intent digestion should stay on the perception side of the surface boundary."""

    class FakeDigestor:
        def digest(self, result):  # noqa: ANN001
            assert result.text == "help"
            return {"classification": "voice_command", "intent": "help"}

    monkeypatch.setattr(
        "organs.D_Voice.voice_intent_digestor.VoiceIntentDigestor",
        FakeDigestor,
    )

    result = mcp_tools.tool_voice_intent_digest({"text": "help"}, _tool_context())

    assert result["success"] is True
    assert result["intent"] == "help"
    assert result["surface"]["surface_role"] == "mcp"
    assert result["surface"]["ingress_kind"] == "perception"
    assert result["surface"]["canonical_truth"] is False
