"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
from __future__ import annotations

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
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Service Discovery - 服务发现与注册"
---

Service Discovery Module

提供分布式服务发现、节点注册和能力注册。
"""

from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import DistributedDiscovery
from nucleus.Z_Microkernel.mesh.discovery.node_registry import NodeRegistry

# capability_registry.py is symlinked to Z-Spore/engine, import from actual location
try:
    from nucleus.Z_Spore.engine.capability_registry import CapabilityRegistry
except ImportError:
    try:
        from nucleus.Z_Microkernel.mesh.discovery.capability_registry import CapabilityRegistry
    except ImportError:
        # Fallback: create a minimal stub
        class CapabilityRegistry:
            """Stub for missing CapabilityRegistry"""
            pass

__all__ = [
    "NodeRegistry",
    "CapabilityRegistry",
    "DistributedDiscovery",
]
