"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Communication Bus - 通讯总线"
---

Communication Bus Module

提供统一的消息总线和领域通讯客户端。
"""

# CognitiveBus is in D-Execution
try:
    from organs.D_Execution.organs.engine.cognitive_bus import CognitiveBus
except ImportError:
    CognitiveBus = None

from nucleus.Z_Microkernel.mesh.bus.domain_bus_client import DomainBusClient

__all__ = [
    "CognitiveBus",
    "DomainBusClient",
]
