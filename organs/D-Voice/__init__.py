# ---
# domain: D-Voice
# layer: root
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P6 voice I/O architecture
# ---
"""
D-Voice — voice I/O organ for the SharedBrain digital twin.

Exports:
- VoiceInputProvider, VoiceOutputProvider (abstract interfaces)
- VoiceConfig, VoiceResult (Pydantic models)
- BaseVoiceInput, BaseVoiceOutput (instantiable base classes)
- WhisperAdapter, STTProviderFactory (STT implementations)
"""

from __future__ import annotations

from .interfaces.base_voice import BaseVoiceInput, BaseVoiceOutput
from .interfaces.voice_io import (
    VoiceConfig,
    VoiceInputProvider,
    VoiceOutputProvider,
    VoiceResult,
)
from .stt.stt_provider import STTProviderFactory
from .stt.whisper_adapter import WhisperAdapter

__all__ = [
    # Interfaces
    "VoiceInputProvider",
    "VoiceOutputProvider",
    # Models
    "VoiceConfig",
    "VoiceResult",
    # Base classes
    "BaseVoiceInput",
    "BaseVoiceOutput",
    # STT
    "WhisperAdapter",
    "STTProviderFactory",
]
