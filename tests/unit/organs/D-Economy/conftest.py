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

import sys
from pathlib import Path

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Resource_Manager
# 内涵 ≝ {EU_Management, Nectar_Rewarding, Quota_Allocation}
# 外延 ≝ {e | e ∈ D-Economy ∧ manages(e, Resources)}
# 功能 ⊢ {ManageEU, TrackNectar, AllocateQuota}
# =============================================================================

"""
测试配置

D-Economy test isolation: ensure the D-Economy organs directory sits at the
FRONT of sys.path so that flat ``import main_controller`` resolves to
``organs/D-Economy/organs/main_controller.py``, not to the identically-named
module inside D-Memory (which is inserted AFTER D-Economy by the global
conftest loop, and therefore ends up at a lower sys.path index).
"""

_PROJECT_ROOT = Path(__file__).resolve().parents[4]
_ECONOMY_ORGANS = str(_PROJECT_ROOT / "organs" / "D-Economy" / "organs")

# Remove any existing entry for the same path so we can move it to the front.
if _ECONOMY_ORGANS in sys.path:
    sys.path.remove(_ECONOMY_ORGANS)
sys.path.insert(0, _ECONOMY_ORGANS)
