from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Continuity/AGENTS.md
Layer: L3
---
D_Continuity 会话管理模块 -- 会话存储、同步、语音队列。

模块列表:
    session_store.py                 -- SessionStore, SessionState
    session_sync.py                  -- SessionSync
    voice_session_particle_queue.py  -- VoiceSessionParticleQueue, get_default_voice_session_particle_queue

清理决策 (2026-05-28): 原为空 __init__.py。现导出各模块主要公共类。
"""

from .session_store import SessionState, SessionStore
from .session_sync import SessionSync
from .voice_session_particle_queue import VoiceSessionParticleQueue, get_default_voice_session_particle_queue

__all__ = [
    # Session Store
    "SessionStore",
    "SessionState",
    # Session Sync
    "SessionSync",
    # Voice Queue
    "VoiceSessionParticleQueue",
    "get_default_voice_session_particle_queue",
]
