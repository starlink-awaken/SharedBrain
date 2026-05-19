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
# Tts Provider ≡ Module
# 内涵 ≝ {Tts, Provider}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TtsProvider)}
# 功能 ⊢ {Tts_Provider, Init_Tts, Validate_Provider}
# =============================================================================

# ---
# domain: D-Voice
# layer: tts
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P6 voice I/O architecture
# ---
"""
TTS Provider Factory — creates VoiceOutputProvider instances by provider type.

Supported providers: elevenlabs, google, azure.
"""


import logging
from collections.abc import Callable

from ..interfaces.voice_io import VoiceConfig, VoiceOutputProvider

_log = logging.getLogger(__name__)

_ProviderFactory = Callable[[VoiceConfig], VoiceOutputProvider]
_PROVIDER_REGISTRY: dict[str, _ProviderFactory] = {}


def _register_defaults() -> None:
    """Register built-in TTS adapter factories."""
    _PROVIDER_REGISTRY["elevenlabs"] = _ElevenLabsFactory
    _PROVIDER_REGISTRY["google"] = _GoogleFactory
    _PROVIDER_REGISTRY["azure"] = _AzureFactory


def _ElevenLabsFactory(config: VoiceConfig) -> VoiceOutputProvider:
    from .tts_adapter import ElevenLabsAdapter
    return ElevenLabsAdapter(config)


def _GoogleFactory(config: VoiceConfig) -> VoiceOutputProvider:
    from .tts_adapter import GoogleTTSAdapter
    return GoogleTTSAdapter(config)


def _AzureFactory(config: VoiceConfig) -> VoiceOutputProvider:
    from .tts_adapter import AzureTTSAdapter
    return AzureTTSAdapter(config)


class TTSProviderFactory:
    """
    Factory for creating VoiceOutputProvider instances by provider type.

    Usage:
        factory = TTSProviderFactory()
        provider = factory.create("elevenlabs", config)
        audio_bytes = provider.synthesize("Hello world")
        provider.stream_audio(audio_bytes)
    """

    def __init__(self) -> None:
        _register_defaults()

    def register(
        self,
        provider_type: str,
        adapter_factory: _ProviderFactory,
    ) -> None:
        """
        Register a custom TTS adapter factory.

        Args:
            provider_type: Provider identifier (e.g. 'my-tts').
            adapter_factory: A callable returning a VoiceOutputProvider.
        """
        _PROVIDER_REGISTRY[provider_type] = adapter_factory
        _log.info(
            "Registered TTS provider: %s -> %s",
            provider_type,
            getattr(adapter_factory, "__name__", repr(adapter_factory)),
        )

    def create(
        self,
        provider_type: str,
        config: VoiceConfig | None = None,
    ) -> VoiceOutputProvider:
        """
        Create a VoiceOutputProvider instance.

        Args:
            provider_type: Provider name ('elevenlabs', 'google', 'azure').
            config: Optional VoiceConfig.

        Returns:
            A VoiceOutputProvider subclass instance.

        Raises:
            ValueError: If provider_type is not registered.
        """
        if not _PROVIDER_REGISTRY:
            _register_defaults()

        if provider_type not in _PROVIDER_REGISTRY:
            available = ", ".join(sorted(_PROVIDER_REGISTRY.keys()))
            raise ValueError(
                f"Unknown TTS provider '{provider_type}'. "
                f"Available: {available}. Use register() to add a new provider."
            )
        factory = _PROVIDER_REGISTRY[provider_type]
        cfg = config or VoiceConfig(provider_type=provider_type)
        return factory(cfg)


__all__ = ["TTSProviderFactory"]
