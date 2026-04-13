# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Compatibility facade for the migrated D-Continuity voice-session queue surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Continuity.organs.session.voice_session_particle_queue"
_PRIVATE_EXPORTS = set()
__all__ = ['QueuedSessionParticle', 'VoiceSessionParticleQueue', 'get_default_voice_session_particle_queue']  # noqa: F822


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
