from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L0-L2
Summary: 'ILS archetype plugin protocols for authorization, health, and event logging.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ils Plugins ≡ Module
# 内涵 ≝ {Ils, Plugins}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IlsPlugins)}
# 功能 ⊢ {Ils_Plugins, Init_Ils, Validate_Plugins}
# =============================================================================



from abc import abstractmethod

from .ils_types import ActionIntent, Event


class AuthorizerPlugin:
    """Abstract authorizer — decides permit/deny for an ActionIntent."""

    @abstractmethod
    def authorize(self, intent: ActionIntent, actor_layer: int) -> tuple[bool, str, str]:
        """Evaluate whether *intent* should be permitted."""


class EventLoggerPlugin:
    """Abstract event logger — persists or forwards ILS audit events."""

    @abstractmethod
    def log(self, event: Event) -> None:
        """Persist or forward *event*."""


class HealthCheckerPlugin:
    """Abstract health checker — reports overall system load/health."""

    @abstractmethod
    def get_system_health(self) -> tuple[float, str]:
        """Return current system health as ``(score, status)``."""
