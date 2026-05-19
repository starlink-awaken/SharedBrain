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
# Stt Provider ≡ Module
# 内涵 ≝ {Stt, Provider}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SttProvider)}
# 功能 ⊢ {Stt_Provider, Init_Stt, Validate_Provider}
# =============================================================================

# ---
# domain: D-Voice
# layer: stt
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P6 voice I/O architecture
# ---
"""
STT Provider Factory — creates STT adapter instances by provider type.

Supported providers: whisper, google, azure.
"""


import logging
from collections.abc import Callable

from ..interfaces.voice_io import VoiceConfig, VoiceInputProvider

_log = logging.getLogger(__name__)

_ProviderFactory = Callable[[VoiceConfig], VoiceInputProvider]
_PROVIDER_REGISTRY: dict[str, _ProviderFactory] = {}


def _register_defaults() -> None:
    """Register built-in provider adapters."""
    try:
        def create_whisper(config: VoiceConfig) -> VoiceInputProvider:
            from .whisper_adapter import WhisperAdapter

            return WhisperAdapter(config)

        _PROVIDER_REGISTRY["whisper"] = create_whisper
    except ImportError:
        _log.warning("WhisperAdapter not available")

    _PROVIDER_REGISTRY["google"] = _GoogleSTTStub
    _PROVIDER_REGISTRY["azure"] = _AzureSTTStub


def _GoogleSTTStub(config: VoiceConfig) -> VoiceInputProvider:
    """Stub for Google Cloud Speech-to-Text."""
    from ..interfaces.base_voice import BaseVoiceInput

    return BaseVoiceInput(config)


def _AzureSTTStub(config: VoiceConfig) -> VoiceInputProvider:
    """Stub for Azure Speech Services."""
    from ..interfaces.base_voice import BaseVoiceInput

    return BaseVoiceInput(config)


class STTProviderFactory:
    """
    Factory for creating VoiceInputProvider instances by provider type.

    Usage:
        factory = STTProviderFactory()
        provider = factory.create("whisper", config)
        result = provider.transcribe(audio_bytes)
    """

    def __init__(self) -> None:
        _register_defaults()

    def register(
        self,
        provider_type: str,
        adapter_factory: _ProviderFactory,
    ) -> None:
        """
        Register a custom STT adapter factory.

        Args:
            provider_type: Provider identifier (e.g. 'my-stt').
            adapter_factory: A callable returning a VoiceInputProvider.
        """
        _PROVIDER_REGISTRY[provider_type] = adapter_factory
        _log.info(
            "Registered STT provider: %s -> %s",
            provider_type,
            getattr(adapter_factory, "__name__", repr(adapter_factory)),
        )

    def create(
        self,
        provider_type: str,
        config: VoiceConfig | None = None,
    ) -> VoiceInputProvider:
        """
        Create a VoiceInputProvider instance.

        Args:
            provider_type: Provider name ('whisper', 'google', 'azure').
            config: Optional VoiceConfig.

        Returns:
            A VoiceInputProvider subclass instance.

        Raises:
            ValueError: If provider_type is not registered.
        """
        if provider_type not in _PROVIDER_REGISTRY:
            available = ", ".join(sorted(_PROVIDER_REGISTRY.keys()))
            raise ValueError(
                f"Unknown STT provider '{provider_type}'. "
                f"Available: {available}. Use register() to add a new provider."
            )
        factory = _PROVIDER_REGISTRY[provider_type]
        cfg = config or VoiceConfig(provider_type=provider_type)
        return factory(cfg)


__all__ = ["STTProviderFactory"]
