from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Base router classes for SOLID-refactored URI routing."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Base ≡ Module
# 内涵 ≝ {Base}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Base)}
# 功能 ⊢ {Init_Base, Execute_Base, Validate_Base}
# =============================================================================



from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from typing import Any

HandlerType = Callable[[str, dict | None], Awaitable[Any] | Any]


class BaseGovernanceRouter(ABC):
    """Abstract base class for governance routers.

    Each router handles a specific domain (committee, hive, approval, etc.)
    and registers its routes via the register() callback.
    """

    def __init__(self) -> None:
        self._routes: list[tuple[str, HandlerType]] = []

    @abstractmethod
    def register_routes(self, register: Callable[[str, HandlerType], None]) -> None:
        """Register all routes for this router.

        Args:
            register: Callback to register a route (domain, handler)
        """
        ...

    def get_routes(self) -> list[tuple[str, HandlerType]]:
        """Return all registered routes."""
        return self._routes


def _default_register(
    router: BaseGovernanceRouter, domain: str, handler: HandlerType
) -> None:
    """Default register callback that collects routes."""
    router._routes.append((domain, handler))
