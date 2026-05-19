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

"""Federated learning, family hive, and identity federation."""

from .family_hive import AccessLevel, FamilyHiveNetwork, FamilyHiveNode, TrustLevel
from .federated_learning import FederatedLearningPlatform, FLRole, GlobalModel, ModelUpdate
from .identity_federation_bridge import FederatedIdentity, IdentityFederationBridge

__all__ = [
    "FederatedLearningPlatform",
    "FLRole",
    "ModelUpdate",
    "GlobalModel",
    "FamilyHiveNetwork",
    "FamilyHiveNode",
    "TrustLevel",
    "AccessLevel",
    "IdentityFederationBridge",
    "FederatedIdentity",
]
