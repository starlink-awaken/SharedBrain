"""
---
Type: Organ
Status: ACTIVE
Version: 0.1.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'D-Economy test conftest — ensures flat imports resolve to D-Economy organs'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

from importlib import import_module

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Resource_Manager
# 内涵 ≝ {EU_Management, Nectar_Rewarding, Quota_Allocation}
# 外延 ≝ {e | e ∈ D-Economy ∧ manages(e, Resources)}
# 功能 ⊢ {ManageEU, TrackNectar, AllocateQuota}
# =============================================================================

if __package__ in {None, ""}:
    from bootstrap import ensure_economy_organs_on_sys_path
else:
    ensure_economy_organs_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_economy_organs_on_sys_path

ensure_economy_organs_on_sys_path()
