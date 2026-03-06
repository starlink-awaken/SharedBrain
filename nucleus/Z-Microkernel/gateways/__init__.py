"""
---
Type: Module
Status: Production
Layer: Z-Microkernel
Summary: Gateway layer for external interfaces
---

Gateway layer providing external interfaces to the microkernel.
"""

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.gateways.cognitive_gateway import CognitiveGateway
from nucleus.Z_Microkernel.gateways.membrane_gateway import MembraneGateway
from nucleus.Z_Microkernel.gateways.uri_router import URIRouter

__all__ = [
    "BaseMembrane",
    "CognitiveGateway",
    "MembraneGateway",
    "URIRouter",
]
