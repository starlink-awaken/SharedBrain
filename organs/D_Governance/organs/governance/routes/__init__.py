from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""Governance route routers - SOLID-refactored URI routing."""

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
