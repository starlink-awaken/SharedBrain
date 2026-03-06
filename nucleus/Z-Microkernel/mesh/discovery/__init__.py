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
