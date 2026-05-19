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
# Voice Session Particle Queue ≡ Module
# 内涵 ≝ {Voice, Session, Particle, Queue}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, VoiceSessionParticleQueue)}
# 功能 ⊢ {Voice_Session, Session_Particle, Particle_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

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
