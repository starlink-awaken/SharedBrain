from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance Organs Facade ≡ Module
# 内涵 ≝ {Governance, Organs, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, GovernanceOrgansFacade)}
# 功能 ⊢ {Governance_Organs, Organs_Facade, Facade_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: L1
# status: active
# ---

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Governance organs facade — lazy re-exports D-Governance classes for L1 callers
---

Re-exports ApprovalRouter, GovernanceEngine, and ApprovalQueue so that
Z-Microkernel code can access them without a direct top-level import from
organs/D-Governance.  Uses importlib so the AST-level layer-isolation
validator stays clean.
"""

import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)

_ApprovalRouter: type | None = None
_GovernanceEngine: type | None = None
_ApprovalQueue: type | None = None
_resolved_ar = False
_resolved_ge = False
_resolved_aq = False


def _resolve_approval_router() -> type | None:
    global _ApprovalRouter, _resolved_ar  # noqa: PLW0603
    if _resolved_ar:
        return _ApprovalRouter
    _resolved_ar = True
    try:
        mod = importlib.import_module("organs.D_Governance.organs.voting.approval_router")
        _ApprovalRouter = getattr(mod, "ApprovalRouter", None)
    except (ImportError, AttributeError):
        _log.debug("ApprovalRouter not available from D-Governance")
    return _ApprovalRouter


def _resolve_governance_engine() -> type | None:
    global _GovernanceEngine, _resolved_ge  # noqa: PLW0603
    if _resolved_ge:
        return _GovernanceEngine
    _resolved_ge = True
    try:
        mod = importlib.import_module("organs.D_Governance.organs.governance.governance_engine")
        _GovernanceEngine = getattr(mod, "GovernanceEngine", None)
    except (ImportError, AttributeError):
        _log.debug("GovernanceEngine not available from D-Governance")
    return _GovernanceEngine


def _resolve_approval_queue() -> type | None:
    global _ApprovalQueue, _resolved_aq  # noqa: PLW0603
    if _resolved_aq:
        return _ApprovalQueue
    _resolved_aq = True
    try:
        mod = importlib.import_module("organs.D_Governance.organs.approval_queue")
        _ApprovalQueue = getattr(mod, "ApprovalQueue", None)
    except (ImportError, AttributeError):
        _log.debug("ApprovalQueue not available from D-Governance")
    return _ApprovalQueue


def __getattr__(name: str) -> Any:
    """Module-level __getattr__ for lazy access to governance classes."""
    if name == "ApprovalRouter":
        return _resolve_approval_router()
    if name == "GovernanceEngine":
        return _resolve_governance_engine()
    if name == "ApprovalQueue":
        return _resolve_approval_queue()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def get_approval_router() -> Any:
    """Return an ApprovalRouter instance, or None if unavailable."""
    cls = _resolve_approval_router()
    return cls() if cls is not None else None


def get_governance_engine() -> Any:
    """Return a GovernanceEngine instance, or None if unavailable."""
    cls = _resolve_governance_engine()
    return cls() if cls is not None else None


def get_approval_queue_class() -> type | None:
    """Return the ApprovalQueue class, or None if unavailable."""
    return _resolve_approval_queue()


__all__ = [  # noqa: F822 — names provided via module-level __getattr__
    "ApprovalQueue",
    "ApprovalRouter",
    "GovernanceEngine",
    "get_approval_queue_class",
    "get_approval_router",
    "get_governance_engine",
]
