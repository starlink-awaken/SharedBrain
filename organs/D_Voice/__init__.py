from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3-Organs
Summary: "Python import alias for the D-Voice organ."
Authority: AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================



from importlib import import_module
from pathlib import Path

_physical_root = Path(__file__).resolve().parents[1] / "D-Voice"
_physical_root_str = str(_physical_root)

if _physical_root.exists() and _physical_root_str not in __path__:
    __path__.append(_physical_root_str)

_PUBLIC_EXPORTS = {
    "BaseVoiceInput": ("organs.D_Voice.interfaces.base_voice", "BaseVoiceInput"),
    "BaseVoiceOutput": ("organs.D_Voice.interfaces.base_voice", "BaseVoiceOutput"),
    "STTProviderFactory": ("organs.D_Voice.stt.stt_provider", "STTProviderFactory"),
    "TTSProviderFactory": ("organs.D_Voice.tts.tts_provider", "TTSProviderFactory"),
    "VoiceConfig": ("organs.D_Voice.interfaces.voice_io", "VoiceConfig"),
    "VoiceInputProvider": ("organs.D_Voice.interfaces.voice_io", "VoiceInputProvider"),
    "VoiceIntentDigestor": ("organs.D_Voice.voice_intent_digestor", "VoiceIntentDigestor"),
    "VoiceOutputProvider": ("organs.D_Voice.interfaces.voice_io", "VoiceOutputProvider"),
    "VoiceResult": ("organs.D_Voice.interfaces.voice_io", "VoiceResult"),
    "VoiceSessionManager": ("organs.D_Voice.voice_session_manager", "VoiceSessionManager"),
    "WhisperAdapter": ("organs.D_Voice.stt.whisper_adapter", "WhisperAdapter"),
}

__all__ = sorted(_PUBLIC_EXPORTS)


def __getattr__(name: str) -> object:
    export = _PUBLIC_EXPORTS.get(name)
    if export is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module_name, attr_name = export
    return getattr(import_module(module_name), attr_name)
