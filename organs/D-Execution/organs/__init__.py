"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""

from __future__ import annotations

import importlib
import logging

from organs.D_Harness.organs.arena.arena_harness import (
    Arena,
    BenchmarkResult,
    Scenario,
    ScenarioResult,
    make_standard_scenarios,
)

from .tool_registry import ParameterSchema, ToolCall, ToolRegistry, ToolResult, ToolSchema

_log = logging.getLogger(__name__)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

__all__ = [
    "Arena",
    "BenchmarkResult",
    "EventBus",
    "InstallContext",
    "LLMConfig",
    "LLMProvider",
    "LLMProviderFactory",
    "LLMResponse",
    "SubAgentRunner",
    "ParameterSchema",
    "ResultBus",
    "Scenario",
    "ScenarioResult",
    "SessionSync",
    "SynthesisEngine",
    "ToolCall",
    "ToolDispatcher",
    "ToolRegistry",
    "ToolResult",
    "ToolSchema",
    "get_default_voice_session_particle_queue",
    "make_event",
    "make_standard_scenarios",
]


def __getattr__(name: str) -> object:
    if name == "InstallContext":
        from .extension_interface import InstallContext

        return InstallContext
    if name == "SubAgentRunner":
        from .sub_agent_runner import SubAgentRunner

        return SubAgentRunner
    if name == "ToolDispatcher":
        from .tool_dispatcher import ToolDispatcher

        return ToolDispatcher
    if name == "SynthesisEngine":
        from .synthesis_engine import SynthesisEngine

        return SynthesisEngine
    if name in {"EventBus", "make_event"}:
        from .engine.event_bus import EventBus, make_event

        exports = {
            "EventBus": EventBus,
            "make_event": make_event,
        }
        return exports[name]
    if name == "SessionSync":
        from organs.D_Continuity.organs.session.session_sync import SessionSync

        return SessionSync
    if name == "ResultBus":
        from .engine.result_bus import ResultBus

        return ResultBus
    if name == "get_default_voice_session_particle_queue":
        from organs.D_Continuity.organs.session.voice_session_particle_queue import (
            get_default_voice_session_particle_queue,
        )

        return get_default_voice_session_particle_queue
    if name in {"LLMConfig", "LLMProvider", "LLMProviderFactory", "LLMResponse"}:
        from .llm_provider import LLMConfig, LLMProvider, LLMProviderFactory, LLMResponse

        exports = {
            "LLMConfig": LLMConfig,
            "LLMProvider": LLMProvider,
            "LLMProviderFactory": LLMProviderFactory,
            "LLMResponse": LLMResponse,
        }
        return exports[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def _init_rate_limiter() -> None:
    """Initialize rate limiter for execution pipeline at module startup."""
    try:
        rl_mod = importlib.import_module("organs.D_Immunity.organs.persistent_rate_limiter")
    except (ImportError, ModuleNotFoundError, AttributeError):
        _log.debug("[D-Execution] PersistentRateLimiter unavailable, skipping rate limiter init")
        return

    try:
        rl_mod.get_rate_limiter()
        _log.debug("[D-Execution] PersistentRateLimiter initialized via organs.D_Immunity")
    except AttributeError:
        _log.debug("[D-Execution] PersistentRateLimiter unavailable, skipping rate limiter init")


_init_rate_limiter()
