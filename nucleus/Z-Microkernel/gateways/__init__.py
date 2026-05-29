from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Module
Status: Production
Layer: Z-Microkernel
Summary: Gateway layer for external interfaces
---

Gateway layer providing external interfaces to the microkernel.
"""

# These adapters are symlink-backed and may be absent in trimmed runtimes.
try:
    from nucleus.Z_Microkernel.gateways.cognitive_gateway import CognitiveGateway
except ImportError:
    CognitiveGateway = None  # type: ignore

try:
    from nucleus.Z_Microkernel.gateways.membrane_gateway import MembraneGateway
except ImportError:
    MembraneGateway = None  # type: ignore

from nucleus.Z_Microkernel.gateways.spore_gateway import SporeGateway, get_spore_gateway
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

try:
    from nucleus.Z_Microkernel.gateways.uri_router import URIRouter
except ImportError:
    URIRouter = None  # type: ignore

__all__ = [
    "BaseMembrane",
    "CognitiveGateway",
    "MembraneGateway",
    "SporeGateway",
    "URIRouter",
    "get_spore_gateway",
]
