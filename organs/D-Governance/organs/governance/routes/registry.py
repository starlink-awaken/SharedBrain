"""Governance router registry - composes all sub-routers."""
from __future__ import annotations

import logging
from typing import Any, Callable

from .base import BaseGovernanceRouter
from .committee import CommitteeRouter
from .cognition import CognitionRouter
from .evolution import EvolutionRouter
from .xai import XAIRouter
from .hive import HiveRouter
from .approval import ApprovalRouter
from .veto import VetoRouter
from .emergency import EmergencyRouter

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
        r.register_routes(lambda domain, action, h: router.register(domain, action, h))
    _log.info("[*] D-Governance domain resources registered via GovernanceRouterRegistry")
