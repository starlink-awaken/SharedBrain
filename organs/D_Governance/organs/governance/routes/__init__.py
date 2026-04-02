"""Governance route routers - SOLID-refactored URI routing."""
from __future__ import annotations

from .base import BaseGovernanceRouter
from .committee import CommitteeRouter
from .cognition import CognitionRouter
from .evolution import EvolutionRouter
from .xai import XAIRouter
from .hive import HiveRouter
from .approval import ApprovalRouter
from .veto import VetoRouter
from .emergency import EmergencyRouter
from .registry import register_governance_routes, _ROUTERS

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
