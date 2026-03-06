"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Boundary protocols - safety mechanisms and fuses"
---

Boundary Protocols Package

Safety mechanisms to prevent infinite loops, unauthorized changes,
and system degradation.
"""

from nucleus.Z_Microkernel.organs.meta_protocol.boundary.manager import (
    BoundaryProtocolManager,
    ErrorTracker,
    PermissionManager,
)

__all__ = [
    "BoundaryProtocolManager",
    "ErrorTracker",
    "PermissionManager",
]
