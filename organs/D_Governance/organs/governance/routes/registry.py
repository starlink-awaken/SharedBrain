from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Governance router registry - composes all sub-routers."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Registry ≡ Module
# 内涵 ≝ {Registry}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Registry)}
# 功能 ⊢ {Init_Registry, Execute_Registry, Validate_Registry}
# =============================================================================



import logging

from .approval import ApprovalRouter
from .base import BaseGovernanceRouter
from .cognition import CognitionRouter
from .committee import CommitteeRouter
from .emergency import EmergencyRouter
from .evolution import EvolutionRouter
from .hive import HiveRouter
from .veto import VetoRouter
from .xai import XAIRouter

_log = logging.getLogger(__name__)

# Router instances - singleton pattern
_committee_router = CommitteeRouter()
_cognition_router = CognitionRouter()
_evolution_router = EvolutionRouter()
_xai_router = XAIRouter()
_hive_router = HiveRouter()
_approval_router = ApprovalRouter()
_veto_router = VetoRouter()
_emergency_router = EmergencyRouter()

_ROUTERS: list[BaseGovernanceRouter] = [
    _committee_router,
    _cognition_router,
    _evolution_router,
    _xai_router,
    _hive_router,
    _approval_router,
    _veto_router,
    _emergency_router,
]


def register_governance_routes(router: object) -> None:
    """Register all governance routes via composed routers.

    This is the backward-compatible entry point that the original
    uri_registrar.register_governance_routes() delegates to.

    Args:
        router: The router instance with register(domain, action, handler) method
    """
    for r in _ROUTERS:
        # Capture router instance by passing it as default arg to avoid late binding
        def register_via(_router: object = router, _r: object = r) -> None:
            _r.register_routes(_router.register)
        register_via()
    _log.info("[*] D-Governance domain resources registered via GovernanceRouterRegistry")
