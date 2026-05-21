from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: tests/unit
Summary: "Public seam contracts for D-Execution continuity helpers and D-Voice runtime exports."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Voice Public Seams ≡ Test
# 内涵 ≝ {Test, Voice, Public, Seams}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVoicePublicSeams)}
# 功能 ⊢ {Test_Voice, Voice_Public, Public_Init}
# =============================================================================

from importlib import import_module, reload

from organs.D_Execution import organs as execution_organs


def test_execution_organs_exports_voice_continuity_helpers():
    assert execution_organs.ToolDispatcher.__name__ == "ToolDispatcher"
    assert execution_organs.EventBus.__name__ == "EventBus"
    assert callable(execution_organs.make_event)
    assert execution_organs.SessionSync.__name__ == "SessionSync"
    assert execution_organs.ResultBus.__name__ == "ResultBus"
    assert callable(execution_organs.get_default_voice_session_particle_queue)


def test_dvoice_package_exports_runtime_voice_surfaces():
    voice_package = reload(import_module("organs.D_Voice"))

    assert voice_package.VoiceConfig.__name__ == "VoiceConfig"
    assert voice_package.VoiceResult.__name__ == "VoiceResult"
    assert voice_package.TTSProviderFactory.__name__ == "TTSProviderFactory"
    assert voice_package.VoiceIntentDigestor.__name__ == "VoiceIntentDigestor"
    assert voice_package.VoiceSessionManager.__name__ == "VoiceSessionManager"
