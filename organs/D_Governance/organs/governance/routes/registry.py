"""
---
Type: Module
Status: ACTIVE
Layer: L3
Domain: D-Governance
Summary: "Governance router registry - composes all sub-routers."
---
"""

from __future__ import annotations

import logging
from typing import Any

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


def register_governance_routes(router: Any) -> None:
    """Register all governance routes via composed routers.

    This is the backward-compatible entry point that the original
    uri_registrar.register_governance_routes() delegates to.

    Args:
        router: The router instance with register(domain, action, handler) method
    """
    for r in _ROUTERS:
        # Capture router instance by passing it as default arg to avoid late binding
        def register_via(_router: Any = router, _r: Any = r) -> None:
            _r.register_routes(_router.register)
        register_via()
    _log.info("[*] D-Governance domain resources registered via GovernanceRouterRegistry")
