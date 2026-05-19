from __future__ import annotations

"""
---
Type: Domain Init
Status: Stable
Layer: L5-Economy
Summary: D-Economy public API — exports core economic organs for use by other domains.
Authority: organs/D-Economy/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# D_Economy_Init ≡ Public_API
# 内涵 ≝ {NectarEngine, EUMonitor, EnergyLedger, ExportedSymbols}
# 外延 ≝ {x | x ∈ D-Economy ∧ public_api(x)}
# 功能 ⊢ {Export, Initialise, ProvideAccess}
# =============================================================================
from organs.D_Economy.organs.energy_ledger import EnergyLedger, InsufficientEnergyError
from organs.D_Economy.organs.eu_monitor import EUAlert, EUMonitor
from organs.D_Economy.organs.nectar_engine import NectarEngine

__all__ = [
    "EnergyLedger",
    "EUAlert",
    "EUMonitor",
    "InsufficientEnergyError",
    "NectarEngine",
]
