from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: tests/unit
Summary: "Voice surface contract tests for perception-bound ingress."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Voice Surface Contracts ≡ Test
# 内涵 ≝ {Test, Voice, Surface, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVoiceSurfaceContracts)}
# 功能 ⊢ {Test_Voice, Voice_Surface, Surface_Init}
# =============================================================================



from organs.D_Voice.interfaces.voice_io import VoiceResult, voice_perception_surface_contract
from organs.D_Voice.voice_intent_digestor import VoiceIntentDigestor


def test_voice_perception_surface_contract_is_non_canonical_projection():
    """Voice ingress should be explicit perception and never canonical truth."""

    surface = voice_perception_surface_contract(session_id="voice-session-1")

    assert surface.surface_role.value == "voice"
    assert surface.ingress_kind.value == "perception"
    assert surface.control_plane == "voice"
    assert surface.canonical_truth is False
    assert surface.allows_mutation() is False


def test_voice_digest_attaches_surface_projection_metadata():
    """Voice intent digestion should carry surface metadata without owning truth."""

    digestor = VoiceIntentDigestor(intent_digestor=None)

    result = digestor.digest(
        VoiceResult(text="help", confidence=0.9),
        context={
            "session_id": "voice-session-2",
            "source": "microphone",
        },
    )

    assert result["classification"] == "voice_command"
    assert result["surface"] == {
        "surface_role": "voice",
        "ingress_kind": "perception",
        "canonical_truth": False,
        "control_plane": "voice",
        "session_id": "voice-session-2",
        "node_id": "",
        "owner_id": "",
        "hive_id": "",
        "governance_scope": "",
        "sovereignty_level": "",
        "risk_tier": "standard",
        "metadata": {"source": "microphone"},
    }
    assert result["context_snapshot"]["surface_role"] == "voice"


class _FailingDigestor:
    def ingest(self, text: str, context: dict[str, object] | None = None) -> object:  # noqa: ARG002
        raise RuntimeError("digestor backend unavailable")


def test_voice_digest_gracefully_falls_back_on_digestor_runtime_error():
    """Runtime digestor failures should degrade to basic intent instead of crash."""

    digestor = VoiceIntentDigestor(intent_digestor=_FailingDigestor())
    context = {"session_id": "voice-session-3", "source": "microphone"}

    result = digestor.digest(
        VoiceResult(text="open dashboard", confidence=0.6),
        context=context,
    )

    assert result["classification"] == "basic_intent"
    assert result["intent"] == "open dashboard"
    assert result["particle_id"].startswith("VOICE-OPEN-DASHBOARD")
    assert result["surface"]["surface_role"] == "voice"
    assert result["surface"]["canonical_truth"] is False
    assert context == {"session_id": "voice-session-3", "source": "microphone"}
