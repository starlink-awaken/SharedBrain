from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L0-L2
Summary: 'ILS archetype default plugin implementations.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ils Defaults ≡ Module
# 内涵 ≝ {Ils, Defaults}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IlsDefaults)}
# 功能 ⊢ {Ils_Defaults, Init_Ils, Validate_Defaults}
# =============================================================================



from .ils_plugins import AuthorizerPlugin, EventLoggerPlugin, HealthCheckerPlugin
from .ils_types import ActionIntent, Event

_READ_OPS: frozenset[str] = frozenset(
    {"read", "get", "list", "query", "ping", "validate", "health", "status"}
)


class DefaultAuthorizer(AuthorizerPlugin):
    """Layer-privilege authorizer."""

    def authorize(
        self,
        intent: ActionIntent,
        actor_layer: int,
    ) -> tuple[bool, str, str]:
        op = intent.operation.lower()
        if op in _READ_OPS:
            return True, "Read operation always permitted", "RULE-R001"
        if actor_layer <= intent.target_layer:
            return (
                True,
                f"Actor L{actor_layer} has privilege over target L{intent.target_layer}",
                "RULE-L001",
            )
        return (
            False,
            f"Actor L{actor_layer} cannot write to L{intent.target_layer} (insufficient privilege)",
            "RULE-L002",
        )


class DefaultEventLogger(EventLoggerPlugin):
    """In-memory event logger suitable for development and testing."""

    def __init__(self) -> None:
        self._events: list[Event] = []

    def log(self, event: Event) -> None:
        self._events.append(event)

    def get_events(self) -> list[Event]:
        return list(self._events)

    def clear(self) -> None:
        self._events.clear()


class DefaultHealthChecker(HealthCheckerPlugin):
    """Baseline health checker — always reports healthy."""

    def get_system_health(self) -> tuple[float, str]:
        return 1.0, "healthy"
