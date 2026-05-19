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
# Base Voice ≡ Module
# 内涵 ≝ {Base, Voice}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, BaseVoice)}
# 功能 ⊢ {Base_Voice, Init_Base, Validate_Voice}
# =============================================================================

# ---
# domain: D-Voice
# layer: interfaces
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P6 voice I/O architecture
# ---
"""
Base voice classes — concrete base implementations for voice input and output.

These are instantiable stubs that return sensible defaults.  Subclass them
to add provider-specific logic (see stt/whisper_adapter.py for an example).
"""


from .voice_io import VoiceConfig, VoiceInputProvider, VoiceOutputProvider, VoiceResult


class BaseVoiceInput(VoiceInputProvider):
    """
    Instantiable base for voice input providers.

    Default transcribe() returns a VoiceResult with empty text.
    Subclass and override transcribe() for real STT behavior.
    """

    def __init__(self, config: VoiceConfig | None = None) -> None:
        self._config = config or VoiceConfig(provider_type="base")
        self._chunks: list[bytes] = []

    def transcribe(self, audio_data: bytes) -> VoiceResult:  # noqa: ARG002
        _ = audio_data
        return VoiceResult(
            text="",
            confidence=0.0,
            duration_seconds=0.0,
            language=self._config.language,
        )

    def get_audio_chunks(self) -> list[bytes]:
        chunks = list(self._chunks)
        self._chunks.clear()
        return chunks

    def add_chunk(self, audio_data: bytes) -> None:
        self._chunks.append(audio_data)


class BaseVoiceOutput(VoiceOutputProvider):
    """
    Instantiable base for voice output providers.

    Default synthesize() returns empty bytes.
    Subclass and override synthesize() for real TTS behavior.
    """

    def __init__(self, config: VoiceConfig | None = None) -> None:
        self._config = config or VoiceConfig(provider_type="base")

    def synthesize(self, text: str) -> bytes:  # noqa: ARG002
        _ = text
        return b""

    def stream_audio(self, audio_data: bytes) -> None:  # noqa: ARG002
        _ = audio_data


__all__ = [
    "BaseVoiceInput",
    "BaseVoiceOutput",
]
