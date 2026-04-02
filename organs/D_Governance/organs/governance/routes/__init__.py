"""Governance route routers - SOLID-refactored URI routing."""
from __future__ import annotations

from .approval import ApprovalRouter
from .base import BaseGovernanceRouter
from .cognition import CognitionRouter
from .committee import CommitteeRouter
from .emergency import EmergencyRouter
from .evolution import EvolutionRouter
from .hive import HiveRouter
from .registry import _ROUTERS, register_governance_routes
from .veto import VetoRouter
from .xai import XAIRouter

__all__ = [
    "BaseGovernanceRouter",
    "CommitteeRouter",
    "CognitionRouter",
    "EvolutionRouter",
    "XAIRouter",
    "HiveRouter",
    "ApprovalRouter",
    "VetoRouter",
    "EmergencyRouter",
    "register_governance_routes",
    "_ROUTERS",
]
